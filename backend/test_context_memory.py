import pytest
import asyncio
from datetime import datetime, timedelta
import tempfile
import shutil
from pathlib import Path
import json
import os

from context_memory import ContextMemoryManager, ConversationHistoryManager, ContextCacheEntry
from storage import JSONStorage

class TestContextCacheEntry:
    """Test ContextCacheEntry functionality"""
    
    def test_cache_entry_creation(self):
        """Test creating a cache entry with proper initialization"""
        customer_id = "test_customer_123"
        context_data = {"name": "John Doe", "preferences": {"language": "en"}}
        
        entry = ContextCacheEntry(
            customer_id=customer_id,
            context_data=context_data,
            last_accessed=datetime.utcnow(),
            last_updated=datetime.utcnow(),
            access_count=1,
            is_dirty=True
        )
        
        assert entry.customer_id == customer_id
        assert entry.context_data == context_data
        assert entry.access_count == 1
        assert entry.is_dirty is True
        assert entry.ttl_seconds == 300  # Default TTL
    
    def test_cache_entry_expiration(self):
        """Test cache entry expiration logic"""
        # Create entry that should be expired
        old_time = datetime.utcnow() - timedelta(seconds=400)
        entry = ContextCacheEntry(
            customer_id="test_customer",
            context_data={},
            last_accessed=old_time,
            last_updated=old_time,
            access_count=1,
            is_dirty=False,
            ttl_seconds=300
        )
        
        assert entry.is_expired() is True
        
        # Create entry that should not be expired
        recent_time = datetime.utcnow() - timedelta(seconds=100)
        entry_fresh = ContextCacheEntry(
            customer_id="test_customer",
            context_data={},
            last_accessed=recent_time,
            last_updated=recent_time,
            access_count=1,
            is_dirty=False,
            ttl_seconds=300
        )
        
        assert entry_fresh.is_expired() is False
    
    def test_cache_entry_touch(self):
        """Test touching a cache entry updates access time and count"""
        entry = ContextCacheEntry(
            customer_id="test_customer",
            context_data={},
            last_accessed=datetime.utcnow() - timedelta(minutes=5),
            last_updated=datetime.utcnow(),
            access_count=1,
            is_dirty=False
        )
        
        original_access_time = entry.last_accessed
        original_count = entry.access_count
        
        entry.touch()
        
        assert entry.last_accessed > original_access_time
        assert entry.access_count == original_count + 1

class TestContextMemoryManager:
    """Test ContextMemoryManager functionality"""
    
    @pytest.fixture
    def temp_storage(self):
        """Create temporary storage for testing"""
        temp_dir = tempfile.mkdtemp()
        storage = JSONStorage(temp_dir)
        yield storage
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def memory_manager(self, temp_storage):
        """Create memory manager with temporary storage"""
        # Patch the global json_storage for testing
        import context_memory
        original_storage = context_memory.json_storage
        context_memory.json_storage = temp_storage
        
        manager = ContextMemoryManager(max_cache_size=5, sync_interval_seconds=1)
        yield manager
        
        # Cleanup
        context_memory.json_storage = original_storage
    
    @pytest.mark.asyncio
    async def test_context_cache_miss_and_set(self, memory_manager):
        """Test cache miss and setting context"""
        customer_id = "test_customer_001"
        
        # Should return None for non-existent customer
        result = await memory_manager.get_context(customer_id)
        assert result is None
        
        # Set context
        context_data = {
            "customer_id": customer_id,
            "name": "John Doe",
            "preferences": {"language": "en", "channel": "email"}
        }
        
        await memory_manager.set_context(customer_id, context_data)
        
        # Should now return the context
        result = await memory_manager.get_context(customer_id)
        assert result == context_data
        assert memory_manager.stats["cache_hits"] == 1
        assert memory_manager.stats["cache_misses"] == 1
    
    @pytest.mark.asyncio
    async def test_context_cache_hit(self, memory_manager):
        """Test cache hit scenario"""
        customer_id = "test_customer_002"
        context_data = {"name": "Jane Smith", "email": "jane@example.com"}
        
        # Set context first
        await memory_manager.set_context(customer_id, context_data)
        
        # First get should be a hit
        result1 = await memory_manager.get_context(customer_id)
        assert result1 == context_data
        
        # Second get should also be a hit
        result2 = await memory_manager.get_context(customer_id)
        assert result2 == context_data
        
        # Should have 2 cache hits and 0 misses (after initial set)
        assert memory_manager.stats["cache_hits"] == 2
    
    @pytest.mark.asyncio
    async def test_context_update(self, memory_manager):
        """Test updating context"""
        customer_id = "test_customer_003"
        initial_context = {"name": "Bob Wilson", "status": "new"}
        
        await memory_manager.set_context(customer_id, initial_context)
        
        # Update context
        updates = {"status": "active", "last_contact": "2024-01-15"}
        await memory_manager.update_context(customer_id, updates)
        
        # Get updated context
        result = await memory_manager.get_context(customer_id)
        expected = {**initial_context, **updates}
        assert result == expected
    
    @pytest.mark.asyncio
    async def test_context_invalidation(self, memory_manager):
        """Test context invalidation"""
        customer_id = "test_customer_004"
        context_data = {"name": "Alice Brown"}
        
        await memory_manager.set_context(customer_id, context_data)
        
        # Verify context exists
        result = await memory_manager.get_context(customer_id)
        assert result == context_data
        
        # Invalidate context
        await memory_manager.invalidate_context(customer_id)
        
        # Context should no longer be in cache
        with memory_manager.cache_lock:
            assert customer_id not in memory_manager.context_cache
    
    @pytest.mark.asyncio
    async def test_cache_eviction_lru(self, memory_manager):
        """Test LRU cache eviction when cache is full"""
        # Fill cache to capacity (5 entries)
        for i in range(5):
            customer_id = f"customer_{i}"
            context_data = {"name": f"Customer {i}"}
            await memory_manager.set_context(customer_id, context_data)
        
        # Access customer_1 to make it more recently used
        await memory_manager.get_context("customer_1")
        
        # Add one more customer (should evict customer_0 as LRU)
        await memory_manager.set_context("customer_5", {"name": "Customer 5"})
        
        # customer_0 should be evicted
        with memory_manager.cache_lock:
            assert "customer_0" not in memory_manager.context_cache
            assert "customer_1" in memory_manager.context_cache  # Should still be there
            assert "customer_5" in memory_manager.context_cache
        
        assert memory_manager.stats["cache_evictions"] == 1
    
    @pytest.mark.asyncio
    async def test_sync_context_to_storage(self, memory_manager, temp_storage):
        """Test synchronizing context to persistent storage"""
        customer_id = "test_customer_sync"
        context_data = {"name": "Sync Test", "email": "sync@test.com"}
        
        # Set dirty context
        await memory_manager.set_context(customer_id, context_data, is_dirty=True)
        
        # Sync to storage
        success = await memory_manager.sync_context_to_storage(customer_id)
        assert success is True
        
        # Verify context is no longer dirty
        with memory_manager.cache_lock:
            entry = memory_manager.context_cache[customer_id]
            assert entry.is_dirty is False
        
        # Verify data was saved to storage
        saved_data = await temp_storage.load_json("context", customer_id)
        assert saved_data is not None
        assert saved_data["name"] == context_data["name"]
        assert saved_data["email"] == context_data["email"]
    
    @pytest.mark.asyncio
    async def test_sync_all_dirty_contexts(self, memory_manager):
        """Test syncing all dirty contexts"""
        # Create multiple dirty contexts
        for i in range(3):
            customer_id = f"dirty_customer_{i}"
            context_data = {"name": f"Dirty Customer {i}"}
            await memory_manager.set_context(customer_id, context_data, is_dirty=True)
        
        # Sync all dirty contexts
        await memory_manager.sync_all_dirty_contexts()
        
        # All contexts should no longer be dirty
        with memory_manager.cache_lock:
            for i in range(3):
                customer_id = f"dirty_customer_{i}"
                if customer_id in memory_manager.context_cache:
                    entry = memory_manager.context_cache[customer_id]
                    assert entry.is_dirty is False
    
    @pytest.mark.asyncio
    async def test_background_tasks_lifecycle(self, memory_manager):
        """Test starting and stopping background tasks"""
        assert memory_manager.is_running is False
        
        # Start background tasks
        await memory_manager.start_background_tasks()
        assert memory_manager.is_running is True
        assert memory_manager.background_task is not None
        
        # Stop background tasks
        await memory_manager.stop_background_tasks()
        assert memory_manager.is_running is False
    
    @pytest.mark.asyncio
    async def test_preload_contexts(self, memory_manager, temp_storage):
        """Test preloading contexts for multiple customers"""
        # Create some contexts in storage first
        customer_ids = ["preload_1", "preload_2", "preload_3"]
        for customer_id in customer_ids:
            context_data = {"name": f"Preload {customer_id}"}
            await temp_storage.save_json("context", customer_id, context_data)
        
        # Preload contexts
        await memory_manager.preload_contexts(customer_ids)
        
        # All contexts should now be in cache
        with memory_manager.cache_lock:
            for customer_id in customer_ids:
                assert customer_id in memory_manager.context_cache
    
    def test_get_cache_stats(self, memory_manager):
        """Test getting cache statistics"""
        stats = memory_manager.get_cache_stats()
        
        assert "cache_hits" in stats
        assert "cache_misses" in stats
        assert "cache_evictions" in stats
        assert "sync_operations" in stats
        assert "sync_errors" in stats
        assert "cache_size" in stats
        assert "dirty_entries" in stats
        assert "max_cache_size" in stats
        assert "hit_rate" in stats
        
        assert stats["max_cache_size"] == 5  # From fixture
        assert isinstance(stats["hit_rate"], float)

class TestConversationHistoryManager:
    """Test ConversationHistoryManager functionality"""
    
    @pytest.fixture
    def temp_storage(self):
        """Create temporary storage for testing"""
        temp_dir = tempfile.mkdtemp()
        storage = JSONStorage(temp_dir)
        yield storage
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def conversation_manager(self, temp_storage):
        """Create conversation manager with temporary storage"""
        import context_memory
        original_storage = context_memory.json_storage
        context_memory.json_storage = temp_storage
        
        memory_manager = ContextMemoryManager(max_cache_size=5)
        conv_manager = ConversationHistoryManager(memory_manager)
        yield conv_manager
        
        context_memory.json_storage = original_storage
    
    @pytest.mark.asyncio
    async def test_add_conversation_turn(self, conversation_manager):
        """Test adding conversation turns to buffer"""
        customer_id = "conv_customer_001"
        turn_data = {
            "speaker": "customer",
            "message": "Hello, I need help with my account",
            "sentiment": "neutral"
        }
        
        await conversation_manager.add_conversation_turn(customer_id, turn_data)
        
        # Check that turn was added to buffer
        with conversation_manager.buffer_lock:
            assert customer_id in conversation_manager.conversation_buffer
            assert len(conversation_manager.conversation_buffer[customer_id]) == 1
            
            stored_turn = conversation_manager.conversation_buffer[customer_id][0]
            assert stored_turn["speaker"] == turn_data["speaker"]
            assert stored_turn["message"] == turn_data["message"]
            assert "timestamp" in stored_turn
    
    @pytest.mark.asyncio
    async def test_conversation_buffer_limit(self, conversation_manager):
        """Test that conversation buffer limits size per customer"""
        customer_id = "conv_customer_002"
        
        # Add more than 50 turns
        for i in range(55):
            turn_data = {
                "speaker": "customer" if i % 2 == 0 else "agent",
                "message": f"Message {i}",
                "turn_number": i
            }
            await conversation_manager.add_conversation_turn(customer_id, turn_data)
        
        # Buffer should be limited to 50 turns
        with conversation_manager.buffer_lock:
            assert len(conversation_manager.conversation_buffer[customer_id]) == 50
            
            # Should contain the last 50 turns
            first_turn = conversation_manager.conversation_buffer[customer_id][0]
            assert first_turn["turn_number"] == 5  # 55 - 50 = 5
    
    @pytest.mark.asyncio
    async def test_flush_conversation_to_context(self, conversation_manager):
        """Test flushing conversation buffer to context"""
        customer_id = "conv_customer_003"
        
        # Add some conversation turns
        turns = [
            {"speaker": "customer", "message": "Hi there"},
            {"speaker": "agent", "message": "Hello! How can I help?"},
            {"speaker": "customer", "message": "I have a billing question"}
        ]
        
        for turn in turns:
            await conversation_manager.add_conversation_turn(customer_id, turn)
        
        # Flush to context
        await conversation_manager.flush_conversation_to_context(customer_id)
        
        # Buffer should be empty
        with conversation_manager.buffer_lock:
            assert len(conversation_manager.conversation_buffer.get(customer_id, [])) == 0
        
        # Context should contain conversation history
        context = await conversation_manager.memory_manager.get_context(customer_id)
        assert context is not None
        assert "conversation_history" in context
        assert len(context["conversation_history"]) == 3
    
    @pytest.mark.asyncio
    async def test_get_recent_conversation_from_buffer(self, conversation_manager):
        """Test getting recent conversation from buffer"""
        customer_id = "conv_customer_004"
        
        # Add conversation turns
        for i in range(15):
            turn_data = {"speaker": "test", "message": f"Message {i}", "turn_id": i}
            await conversation_manager.add_conversation_turn(customer_id, turn_data)
        
        # Get recent conversation (limit 10)
        recent = await conversation_manager.get_recent_conversation(customer_id, limit=10)
        
        assert len(recent) == 10
        # Should get the last 10 turns
        assert recent[0]["turn_id"] == 5  # 15 - 10 = 5
        assert recent[-1]["turn_id"] == 14
    
    @pytest.mark.asyncio
    async def test_get_recent_conversation_from_context(self, conversation_manager):
        """Test getting recent conversation from context when not in buffer"""
        customer_id = "conv_customer_005"
        
        # Set context with conversation history directly
        context_data = {
            "conversation_history": [
                {"speaker": "customer", "message": "Previous conversation 1"},
                {"speaker": "agent", "message": "Previous response 1"},
                {"speaker": "customer", "message": "Previous conversation 2"}
            ]
        }
        
        await conversation_manager.memory_manager.set_context(customer_id, context_data)
        
        # Get recent conversation
        recent = await conversation_manager.get_recent_conversation(customer_id, limit=5)
        
        assert len(recent) == 3
        assert recent[0]["message"] == "Previous conversation 1"

class TestContextMemoryIntegration:
    """Integration tests for context memory system"""
    
    @pytest.fixture
    def temp_storage(self):
        """Create temporary storage for testing"""
        temp_dir = tempfile.mkdtemp()
        storage = JSONStorage(temp_dir)
        yield storage
        shutil.rmtree(temp_dir)
    
    @pytest.mark.asyncio
    async def test_context_persistence_across_sessions(self, temp_storage):
        """Test that context persists across different manager instances"""
        import context_memory
        original_storage = context_memory.json_storage
        context_memory.json_storage = temp_storage
        
        customer_id = "persistent_customer"
        context_data = {"name": "Persistent User", "session": "session_1"}
        
        # First manager instance
        manager1 = ContextMemoryManager()
        await manager1.set_context(customer_id, context_data, is_dirty=True)
        await manager1.sync_context_to_storage(customer_id)
        
        # Second manager instance (simulating restart)
        manager2 = ContextMemoryManager()
        retrieved_context = await manager2.get_context(customer_id)
        
        assert retrieved_context is not None
        assert retrieved_context["name"] == context_data["name"]
        assert retrieved_context["session"] == context_data["session"]
        
        context_memory.json_storage = original_storage
    
    @pytest.mark.asyncio
    async def test_concurrent_context_operations(self, temp_storage):
        """Test concurrent context operations"""
        import context_memory
        original_storage = context_memory.json_storage
        context_memory.json_storage = temp_storage
        
        manager = ContextMemoryManager()
        customer_id = "concurrent_customer"
        
        # Concurrent operations
        async def set_context_task(suffix):
            context_data = {"name": f"User {suffix}", "operation": f"set_{suffix}"}
            await manager.set_context(f"{customer_id}_{suffix}", context_data)
        
        async def get_context_task(suffix):
            return await manager.get_context(f"{customer_id}_{suffix}")
        
        # Run concurrent set operations
        await asyncio.gather(*[set_context_task(i) for i in range(5)])
        
        # Run concurrent get operations
        results = await asyncio.gather(*[get_context_task(i) for i in range(5)])
        
        # All operations should succeed
        for i, result in enumerate(results):
            assert result is not None
            assert result["name"] == f"User {i}"
        
        context_memory.json_storage = original_storage

if __name__ == "__main__":
    pytest.main([__file__, "-v"])