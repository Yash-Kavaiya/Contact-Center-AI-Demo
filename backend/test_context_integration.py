#!/usr/bin/env python3
"""
Integration test for context memory management system
Tests the complete workflow including background tasks and synchronization
"""

import asyncio
import tempfile
import shutil
from pathlib import Path
import json

from context_memory import ContextMemoryManager, ConversationHistoryManager
from storage import JSONStorage

async def test_context_memory_integration():
    """Test complete context memory workflow"""
    print("Starting context memory integration test...")
    
    # Create temporary storage
    temp_dir = tempfile.mkdtemp()
    temp_storage = JSONStorage(temp_dir)
    
    try:
        # Patch global storage
        import context_memory
        original_storage = context_memory.json_storage
        context_memory.json_storage = temp_storage
        
        # Create memory manager
        manager = ContextMemoryManager(max_cache_size=3, sync_interval_seconds=2)
        conv_manager = ConversationHistoryManager(manager)
        
        print("✓ Created memory manager and conversation manager")
        
        # Start background tasks
        await manager.start_background_tasks()
        print("✓ Started background tasks")
        
        # Test 1: Basic context operations
        customer_id = "test_customer_001"
        context_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "preferences": {"language": "en", "channel": "email"}
        }
        
        await manager.set_context(customer_id, context_data)
        retrieved = await manager.get_context(customer_id)
        assert retrieved == context_data
        print("✓ Basic context set/get operations work")
        
        # Test 2: Conversation history
        conversation_turns = [
            {"speaker": "customer", "message": "Hello, I need help"},
            {"speaker": "agent", "message": "Hi! How can I assist you?"},
            {"speaker": "customer", "message": "I have a billing question"}
        ]
        
        for turn in conversation_turns:
            await conv_manager.add_conversation_turn(customer_id, turn)
        
        recent_conv = await conv_manager.get_recent_conversation(customer_id)
        assert len(recent_conv) == 3
        print("✓ Conversation history management works")
        
        # Test 3: Context updates
        updates = {"status": "active", "last_contact": "2024-01-15"}
        await manager.update_context(customer_id, updates)
        
        updated_context = await manager.get_context(customer_id)
        assert updated_context["status"] == "active"
        assert updated_context["last_contact"] == "2024-01-15"
        print("✓ Context updates work")
        
        # Test 4: Cache eviction (add more than max_cache_size)
        for i in range(5):  # More than max_cache_size=3
            test_customer = f"eviction_test_{i}"
            test_data = {"name": f"Customer {i}"}
            await manager.set_context(test_customer, test_data)
        
        stats = manager.get_cache_stats()
        assert stats["cache_evictions"] > 0
        print("✓ Cache eviction works")
        
        # Test 5: Background synchronization
        # Wait for background sync to occur
        await asyncio.sleep(3)
        
        # Check that contexts were synced to storage
        synced_data = await temp_storage.load_json("context", customer_id)
        assert synced_data is not None
        assert synced_data["name"] == "John Doe"
        print("✓ Background synchronization works")
        
        # Test 6: Flush conversation to context
        await conv_manager.flush_conversation_to_context(customer_id)
        
        context_with_conv = await manager.get_context(customer_id)
        assert "conversation_history" in context_with_conv
        assert len(context_with_conv["conversation_history"]) == 3
        print("✓ Conversation flush to context works")
        
        # Test 7: Memory statistics
        stats = manager.get_cache_stats()
        assert "cache_hits" in stats
        assert "cache_misses" in stats
        assert "hit_rate" in stats
        assert isinstance(stats["hit_rate"], float)
        print("✓ Memory statistics work")
        
        # Stop background tasks
        await manager.stop_background_tasks()
        print("✓ Background tasks stopped cleanly")
        
        print("\n🎉 All integration tests passed!")
        print(f"Final stats: {stats}")
        
        # Restore original storage
        context_memory.json_storage = original_storage
        
    finally:
        # Cleanup
        shutil.rmtree(temp_dir)

async def test_concurrent_operations():
    """Test concurrent context operations"""
    print("\nTesting concurrent operations...")
    
    temp_dir = tempfile.mkdtemp()
    temp_storage = JSONStorage(temp_dir)
    
    try:
        import context_memory
        original_storage = context_memory.json_storage
        context_memory.json_storage = temp_storage
        
        manager = ContextMemoryManager(max_cache_size=10)
        
        # Concurrent context operations
        async def worker(worker_id):
            for i in range(5):
                customer_id = f"worker_{worker_id}_customer_{i}"
                context_data = {
                    "worker_id": worker_id,
                    "customer_number": i,
                    "name": f"Customer {worker_id}-{i}"
                }
                
                await manager.set_context(customer_id, context_data)
                retrieved = await manager.get_context(customer_id)
                assert retrieved["worker_id"] == worker_id
                
                # Update context
                await manager.update_context(customer_id, {"updated": True})
        
        # Run 3 workers concurrently
        await asyncio.gather(*[worker(i) for i in range(3)])
        
        stats = manager.get_cache_stats()
        print(f"✓ Concurrent operations completed. Cache size: {stats['cache_size']}")
        
        context_memory.json_storage = original_storage
        
    finally:
        shutil.rmtree(temp_dir)

async def main():
    """Run all integration tests"""
    await test_context_memory_integration()
    await test_concurrent_operations()
    print("\n✅ All integration tests completed successfully!")

if __name__ == "__main__":
    asyncio.run(main())