"""
Context Memory Management System
Handles in-memory caching, background tasks for context updates, and synchronization
"""

import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import json
from dataclasses import dataclass, asdict
from threading import Lock
import logging

from storage import json_storage, memory_cache
from models import CustomerContext

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ContextCacheEntry:
    """Represents a cached context entry with metadata"""
    customer_id: str
    context_data: Dict[str, Any]
    last_accessed: datetime
    last_updated: datetime
    access_count: int
    is_dirty: bool  # Indicates if cache differs from persistent storage
    ttl_seconds: int = 300  # 5 minutes default TTL

    def is_expired(self) -> bool:
        """Check if cache entry has expired"""
        return datetime.utcnow() - self.last_updated > timedelta(seconds=self.ttl_seconds)
    
    def touch(self):
        """Update last accessed time and increment access count"""
        self.last_accessed = datetime.utcnow()
        self.access_count += 1

class ContextMemoryManager:
    """Advanced memory management for customer context with background synchronization"""
    
    def __init__(self, max_cache_size: int = 1000, sync_interval_seconds: int = 60):
        self.max_cache_size = max_cache_size
        self.sync_interval_seconds = sync_interval_seconds
        self.context_cache: Dict[str, ContextCacheEntry] = {}
        self.cache_lock = Lock()
        self.background_task = None
        self.is_running = False
        
        # Statistics
        self.stats = {
            "cache_hits": 0,
            "cache_misses": 0,
            "cache_evictions": 0,
            "sync_operations": 0,
            "sync_errors": 0
        }
    
    async def start_background_tasks(self):
        """Start background tasks for cache management"""
        if not self.is_running:
            self.is_running = True
            self.background_task = asyncio.create_task(self._background_sync_loop())
            logger.info("Context memory manager background tasks started")
    
    async def stop_background_tasks(self):
        """Stop background tasks"""
        self.is_running = False
        if self.background_task:
            self.background_task.cancel()
            try:
                await self.background_task
            except asyncio.CancelledError:
                pass
        logger.info("Context memory manager background tasks stopped")
    
    async def get_context(self, customer_id: str) -> Optional[Dict[str, Any]]:
        """Get customer context from cache or load from storage"""
        with self.cache_lock:
            # Check if context is in cache
            if customer_id in self.context_cache:
                entry = self.context_cache[customer_id]
                
                # Check if entry is expired
                if entry.is_expired():
                    logger.info(f"Cache entry expired for customer {customer_id}")
                    del self.context_cache[customer_id]
                else:
                    entry.touch()
                    self.stats["cache_hits"] += 1
                    logger.debug(f"Cache hit for customer {customer_id}")
                    return entry.context_data.copy()
        
        # Cache miss - load from storage
        self.stats["cache_misses"] += 1
        logger.debug(f"Cache miss for customer {customer_id}")
        
        # Try to load from JSON storage
        context_data = await json_storage.load_json("context", customer_id)
        if context_data:
            await self.set_context(customer_id, context_data, is_dirty=False)
            return context_data
        
        return None
    
    async def set_context(self, customer_id: str, context_data: Dict[str, Any], is_dirty: bool = True):
        """Set customer context in cache"""
        with self.cache_lock:
            # Check if cache is full and evict if necessary
            if len(self.context_cache) >= self.max_cache_size and customer_id not in self.context_cache:
                await self._evict_least_recently_used()
            
            # Create or update cache entry
            now = datetime.utcnow()
            if customer_id in self.context_cache:
                entry = self.context_cache[customer_id]
                entry.context_data = context_data.copy()
                entry.last_updated = now
                entry.is_dirty = is_dirty
                entry.touch()
            else:
                entry = ContextCacheEntry(
                    customer_id=customer_id,
                    context_data=context_data.copy(),
                    last_accessed=now,
                    last_updated=now,
                    access_count=1,
                    is_dirty=is_dirty
                )
                self.context_cache[customer_id] = entry
        
        logger.debug(f"Context cached for customer {customer_id}")
    
    async def update_context(self, customer_id: str, updates: Dict[str, Any]):
        """Update specific fields in customer context"""
        with self.cache_lock:
            if customer_id in self.context_cache:
                entry = self.context_cache[customer_id]
                entry.context_data.update(updates)
                entry.last_updated = datetime.utcnow()
                entry.is_dirty = True
                entry.touch()
                logger.debug(f"Context updated for customer {customer_id}")
            else:
                # Load existing context and update
                existing_context = await self.get_context(customer_id)
                if existing_context:
                    existing_context.update(updates)
                    await self.set_context(customer_id, existing_context, is_dirty=True)
    
    async def invalidate_context(self, customer_id: str):
        """Remove customer context from cache"""
        with self.cache_lock:
            if customer_id in self.context_cache:
                del self.context_cache[customer_id]
                logger.debug(f"Context invalidated for customer {customer_id}")
    
    async def sync_context_to_storage(self, customer_id: str) -> bool:
        """Synchronize a specific customer context to persistent storage"""
        with self.cache_lock:
            if customer_id not in self.context_cache:
                return False
            
            entry = self.context_cache[customer_id]
            if not entry.is_dirty:
                return True  # No sync needed
            
            context_data = entry.context_data.copy()
        
        try:
            success = await json_storage.save_json("context", customer_id, context_data)
            if success:
                with self.cache_lock:
                    if customer_id in self.context_cache:
                        self.context_cache[customer_id].is_dirty = False
                self.stats["sync_operations"] += 1
                logger.debug(f"Context synced to storage for customer {customer_id}")
                return True
            else:
                self.stats["sync_errors"] += 1
                logger.error(f"Failed to sync context to storage for customer {customer_id}")
                return False
        except Exception as e:
            self.stats["sync_errors"] += 1
            logger.error(f"Error syncing context for customer {customer_id}: {e}")
            return False
    
    async def sync_all_dirty_contexts(self):
        """Synchronize all dirty contexts to persistent storage"""
        dirty_customers = []
        with self.cache_lock:
            dirty_customers = [
                customer_id for customer_id, entry in self.context_cache.items()
                if entry.is_dirty
            ]
        
        if dirty_customers:
            logger.info(f"Syncing {len(dirty_customers)} dirty contexts to storage")
            sync_tasks = [self.sync_context_to_storage(customer_id) for customer_id in dirty_customers]
            results = await asyncio.gather(*sync_tasks, return_exceptions=True)
            
            successful_syncs = sum(1 for result in results if result is True)
            logger.info(f"Successfully synced {successful_syncs}/{len(dirty_customers)} contexts")
    
    async def _evict_least_recently_used(self):
        """Evict the least recently used cache entry"""
        if not self.context_cache:
            return
        
        # Find LRU entry
        lru_customer_id = min(
            self.context_cache.keys(),
            key=lambda cid: self.context_cache[cid].last_accessed
        )
        
        # Sync if dirty before evicting
        entry = self.context_cache[lru_customer_id]
        if entry.is_dirty:
            await self.sync_context_to_storage(lru_customer_id)
        
        del self.context_cache[lru_customer_id]
        self.stats["cache_evictions"] += 1
        logger.debug(f"Evicted LRU context for customer {lru_customer_id}")
    
    async def _background_sync_loop(self):
        """Background task for periodic synchronization"""
        logger.info(f"Starting background sync loop (interval: {self.sync_interval_seconds}s)")
        
        while self.is_running:
            try:
                await asyncio.sleep(self.sync_interval_seconds)
                if self.is_running:
                    await self.sync_all_dirty_contexts()
                    await self._cleanup_expired_entries()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in background sync loop: {e}")
    
    async def _cleanup_expired_entries(self):
        """Remove expired entries from cache"""
        expired_customers = []
        with self.cache_lock:
            expired_customers = [
                customer_id for customer_id, entry in self.context_cache.items()
                if entry.is_expired()
            ]
        
        for customer_id in expired_customers:
            # Sync if dirty before removing
            entry = self.context_cache[customer_id]
            if entry.is_dirty:
                await self.sync_context_to_storage(customer_id)
            
            with self.cache_lock:
                if customer_id in self.context_cache:
                    del self.context_cache[customer_id]
        
        if expired_customers:
            logger.info(f"Cleaned up {len(expired_customers)} expired cache entries")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        with self.cache_lock:
            cache_size = len(self.context_cache)
            dirty_count = sum(1 for entry in self.context_cache.values() if entry.is_dirty)
            
            return {
                **self.stats,
                "cache_size": cache_size,
                "dirty_entries": dirty_count,
                "max_cache_size": self.max_cache_size,
                "hit_rate": (
                    self.stats["cache_hits"] / (self.stats["cache_hits"] + self.stats["cache_misses"])
                    if (self.stats["cache_hits"] + self.stats["cache_misses"]) > 0 else 0
                )
            }
    
    async def preload_contexts(self, customer_ids: List[str]):
        """Preload contexts for a list of customers"""
        logger.info(f"Preloading contexts for {len(customer_ids)} customers")
        
        load_tasks = []
        for customer_id in customer_ids:
            if customer_id not in self.context_cache:
                load_tasks.append(self.get_context(customer_id))
        
        if load_tasks:
            await asyncio.gather(*load_tasks, return_exceptions=True)
            logger.info(f"Preloaded {len(load_tasks)} contexts")

# Global context memory manager instance
context_memory_manager = ContextMemoryManager()

class ConversationHistoryManager:
    """Manages conversation history and context updates"""
    
    def __init__(self, memory_manager: ContextMemoryManager):
        self.memory_manager = memory_manager
        self.conversation_buffer: Dict[str, List[Dict[str, Any]]] = {}
        self.buffer_lock = Lock()
    
    async def add_conversation_turn(self, customer_id: str, turn_data: Dict[str, Any]):
        """Add a conversation turn to the buffer"""
        with self.buffer_lock:
            if customer_id not in self.conversation_buffer:
                self.conversation_buffer[customer_id] = []
            
            turn_data["timestamp"] = datetime.utcnow().isoformat()
            self.conversation_buffer[customer_id].append(turn_data)
            
            # Limit buffer size per customer
            if len(self.conversation_buffer[customer_id]) > 50:
                self.conversation_buffer[customer_id] = self.conversation_buffer[customer_id][-50:]
    
    async def flush_conversation_to_context(self, customer_id: str):
        """Flush conversation buffer to customer context"""
        with self.buffer_lock:
            if customer_id not in self.conversation_buffer:
                return
            
            conversation_turns = self.conversation_buffer[customer_id].copy()
            self.conversation_buffer[customer_id] = []
        
        if conversation_turns:
            # Update context with conversation history
            context_updates = {
                "conversation_history": conversation_turns,
                "last_conversation_update": datetime.utcnow().isoformat()
            }
            
            await self.memory_manager.update_context(customer_id, context_updates)
            logger.debug(f"Flushed {len(conversation_turns)} conversation turns for customer {customer_id}")
    
    async def get_recent_conversation(self, customer_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent conversation turns for a customer"""
        with self.buffer_lock:
            if customer_id in self.conversation_buffer:
                return self.conversation_buffer[customer_id][-limit:]
        
        # If not in buffer, try to get from context
        context = await self.memory_manager.get_context(customer_id)
        if context and "conversation_history" in context:
            return context["conversation_history"][-limit:]
        
        return []

# Global conversation history manager
conversation_history_manager = ConversationHistoryManager(context_memory_manager)