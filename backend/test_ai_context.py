import pytest
import asyncio
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
import json
import os
import tempfile
import shutil
from pathlib import Path

from main import app
from database import get_db, Base
from orm_models import CustomerORM, CustomerContextORM, InteractionORM
from models import CustomerContext, CustomerProfile, EmotionalProfile, CustomerPreferences
from storage import json_storage, memory_cache

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_contactcenter.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="function")
def setup_test_db():
    """Setup test database and clean up after tests"""
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Setup test data directory
    test_data_dir = tempfile.mkdtemp()
    original_base_path = json_storage.base_path
    json_storage.base_path = Path(test_data_dir)
    
    # Recreate subdirectories
    (json_storage.base_path / "customers").mkdir(exist_ok=True)
    (json_storage.base_path / "interactions").mkdir(exist_ok=True)
    (json_storage.base_path / "analytics").mkdir(exist_ok=True)
    (json_storage.base_path / "context").mkdir(exist_ok=True)
    
    yield
    
    # Cleanup database
    db = TestingSessionLocal()
    try:
        # Clear all tables
        db.execute("DELETE FROM ai_assistance_logs")
        db.execute("DELETE FROM transcript_segments")
        db.execute("DELETE FROM customer_contexts")
        db.execute("DELETE FROM interactions")
        db.execute("DELETE FROM customers")
        db.execute("DELETE FROM agents")
        db.commit()
    except:
        db.rollback()
    finally:
        db.close()
    
    # Restore original storage path
    json_storage.base_path = original_base_path
    shutil.rmtree(test_data_dir, ignore_errors=True)
    
    # Clear memory cache
    memory_cache.clear_category("general")

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def sample_customer_data():
    """Sample customer data for testing"""
    return {
        "id": "test_customer_001",
        "first_name": "John",
        "last_name": "Doe",
        "email": "john.doe@example.com",
        "phone": "+1-555-123-4567",
        "preferred_language": "en",
        "timezone": "UTC",
        "lifetime_value": 1500.0,
        "churn_risk_score": 0.3,
        "current_emotional_state": "calm",
        "patience_level": 0.7,
        "communication_style": "professional",
        "preferred_channels": ["email", "chat"],
        "contact_time_preferences": {"preferred_hours": "9-17"},
        "accessibility_needs": []
    }

@pytest.fixture
def sample_context_data():
    """Sample context data for testing"""
    return CustomerContext(
        customer_id="test_customer_001",
        interaction_history=[
            {
                "interaction_id": "int_001",
                "channel": "email",
                "start_time": datetime.utcnow().isoformat(),
                "status": "completed",
                "sentiment": 0.5,
                "is_resolved": True
            }
        ],
        preferences=CustomerPreferences(
            preferred_channels=["email", "chat"],
            language_preference="en"
        ),
        emotional_profile=EmotionalProfile(
            current_state="calm",
            patience_level=0.7,
            communication_style="professional"
        ),
        predicted_needs=[
            {"need": "technical_support", "confidence": 0.8}
        ],
        lifetime_value=1500.0,
        churn_risk=0.3,
        context_summary="Professional customer with technical background"
    )

class TestAIContextStorage:
    """Test AI Context storage and retrieval functionality"""
    
    def test_create_customer_context(self, client, setup_test_db, sample_customer_data, sample_context_data):
        """Test creating a new customer context"""
        # First create a customer in the database
        db = TestingSessionLocal()
        customer = CustomerORM(**sample_customer_data)
        db.add(customer)
        db.commit()
        db.close()
        
        # Test creating context
        response = client.post(
            f"/api/context/customer/{sample_customer_data['id']}",
            json=sample_context_data.dict()
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "context_version" in data
        assert data["context_version"] == 1
    
    def test_get_customer_context(self, client, setup_test_db, sample_customer_data, sample_context_data):
        """Test retrieving customer context"""
        # Setup customer and context
        db = TestingSessionLocal()
        customer = CustomerORM(**sample_customer_data)
        db.add(customer)
        db.commit()
        
        context_orm = CustomerContextORM(
            customer_id=sample_customer_data["id"],
            context_summary=sample_context_data.context_summary,
            predicted_needs=sample_context_data.predicted_needs
        )
        db.add(context_orm)
        db.commit()
        db.close()
        
        # Test retrieval
        response = client.get(f"/api/context/customer/{sample_customer_data['id']}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["customer_id"] == sample_customer_data["id"]
        assert data["context_summary"] == sample_context_data.context_summary
        assert data["lifetime_value"] == sample_customer_data["lifetime_value"]
    
    def test_update_customer_context(self, client, setup_test_db, sample_customer_data, sample_context_data):
        """Test updating existing customer context"""
        # Setup customer
        db = TestingSessionLocal()
        customer = CustomerORM(**sample_customer_data)
        db.add(customer)
        db.commit()
        db.close()
        
        # Create initial context
        client.post(
            f"/api/context/customer/{sample_customer_data['id']}",
            json=sample_context_data.dict()
        )
        
        # Update context
        updated_context = sample_context_data.copy()
        updated_context.context_summary = "Updated summary with new insights"
        updated_context.churn_risk = 0.5
        
        response = client.post(
            f"/api/context/customer/{sample_customer_data['id']}",
            json=updated_context.dict()
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["context_version"] == 2
        
        # Verify update
        get_response = client.get(f"/api/context/customer/{sample_customer_data['id']}")
        get_data = get_response.json()
        assert get_data["context_summary"] == "Updated summary with new insights"
        assert get_data["churn_risk"] == 0.5
    
    def test_get_customer_context_not_found(self, client, setup_test_db):
        """Test retrieving context for non-existent customer"""
        response = client.get("/api/context/customer/nonexistent_customer")
        
        assert response.status_code == 404
        assert "Customer not found" in response.json()["detail"]
    
    def test_delete_customer_context(self, client, setup_test_db, sample_customer_data, sample_context_data):
        """Test deleting customer context"""
        # Setup customer and context
        db = TestingSessionLocal()
        customer = CustomerORM(**sample_customer_data)
        db.add(customer)
        db.commit()
        db.close()
        
        client.post(
            f"/api/context/customer/{sample_customer_data['id']}",
            json=sample_context_data.dict()
        )
        
        # Delete context
        response = client.delete(f"/api/context/customer/{sample_customer_data['id']}")
        
        assert response.status_code == 200
        assert "deleted successfully" in response.json()["message"]
        
        # Verify deletion - should return 404 when trying to get context
        get_response = client.get(f"/api/context/customer/{sample_customer_data['id']}")
        assert get_response.status_code == 404

class TestAIContextWithInteractions:
    """Test AI Context functionality with interaction history"""
    
    def test_context_with_interaction_history(self, client, setup_test_db, sample_customer_data):
        """Test context retrieval includes interaction history"""
        # Setup customer
        db = TestingSessionLocal()
        customer = CustomerORM(**sample_customer_data)
        db.add(customer)
        db.commit()
        
        # Add sample interactions
        interactions = [
            InteractionORM(
                id="int_001",
                customer_id=sample_customer_data["id"],
                channel="email",
                status="completed",
                start_time=datetime.utcnow() - timedelta(days=1),
                end_time=datetime.utcnow() - timedelta(days=1, hours=-1),
                overall_sentiment=0.8,
                emotional_state="satisfied",
                is_resolved=True,
                customer_satisfaction=4.5
            ),
            InteractionORM(
                id="int_002",
                customer_id=sample_customer_data["id"],
                channel="chat",
                status="completed",
                start_time=datetime.utcnow() - timedelta(days=5),
                end_time=datetime.utcnow() - timedelta(days=5, hours=-1),
                overall_sentiment=0.2,
                emotional_state="frustrated",
                is_resolved=True,
                customer_satisfaction=2.0
            )
        ]
        
        for interaction in interactions:
            db.add(interaction)
        db.commit()
        db.close()
        
        # Get context
        response = client.get(f"/api/context/customer/{sample_customer_data['id']}")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["interaction_history"]) == 2
        
        # Verify interaction details
        history = data["interaction_history"]
        assert history[0]["interaction_id"] == "int_001"  # Most recent first
        assert history[0]["channel"] == "email"
        assert history[0]["sentiment"] == 0.8
        assert history[1]["interaction_id"] == "int_002"
    
    def test_get_interaction_history_endpoint(self, client, setup_test_db, sample_customer_data):
        """Test dedicated interaction history endpoint"""
        # Setup customer and interactions
        db = TestingSessionLocal()
        customer = CustomerORM(**sample_customer_data)
        db.add(customer)
        
        # Add interactions spanning different time periods
        for i in range(5):
            interaction = InteractionORM(
                id=f"int_{i:03d}",
                customer_id=sample_customer_data["id"],
                channel="email" if i % 2 == 0 else "chat",
                status="completed",
                start_time=datetime.utcnow() - timedelta(days=i*2),
                end_time=datetime.utcnow() - timedelta(days=i*2, hours=-1),
                overall_sentiment=0.5 + (i * 0.1),
                is_resolved=True
            )
            db.add(interaction)
        
        db.commit()
        db.close()
        
        # Test history retrieval
        response = client.get(f"/api/context/customer/{sample_customer_data['id']}/history?limit=3&days=10")
        
        assert response.status_code == 200
        data = response.json()
        assert data["customer_id"] == sample_customer_data["id"]
        assert data["total_interactions"] == 3  # Limited by limit parameter
        assert len(data["interactions"]) == 3
        
        # Verify interactions are ordered by most recent first
        interactions = data["interactions"]
        assert interactions[0]["interaction_id"] == "int_000"
        assert interactions[1]["interaction_id"] == "int_001"
    
    def test_get_customer_summary(self, client, setup_test_db, sample_customer_data):
        """Test customer context summary endpoint"""
        # Setup customer
        db = TestingSessionLocal()
        customer = CustomerORM(**sample_customer_data)
        db.add(customer)
        
        # Add context
        context_orm = CustomerContextORM(
            customer_id=sample_customer_data["id"],
            context_summary="VIP customer with technical expertise",
            predicted_needs=[{"need": "advanced_support", "confidence": 0.9}]
        )
        db.add(context_orm)
        
        # Add sample interactions for stats
        interactions = [
            InteractionORM(
                id="int_001",
                customer_id=sample_customer_data["id"],
                channel="email",
                status="completed",
                is_resolved=True,
                customer_satisfaction=5.0
            ),
            InteractionORM(
                id="int_002",
                customer_id=sample_customer_data["id"],
                channel="chat",
                status="completed",
                is_resolved=False,
                customer_satisfaction=3.0
            )
        ]
        
        for interaction in interactions:
            db.add(interaction)
        
        db.commit()
        db.close()
        
        # Get summary
        response = client.get(f"/api/context/customer/{sample_customer_data['id']}/summary")
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify summary structure
        assert "customer_profile" in data
        assert "context_info" in data
        assert "emotional_profile" in data
        assert "interaction_stats" in data
        assert "risk_indicators" in data
        
        # Verify calculated stats
        stats = data["interaction_stats"]
        assert stats["total_interactions_30d"] == 2
        assert stats["resolution_rate"] == 0.5  # 1 out of 2 resolved
        assert stats["average_satisfaction"] == 4.0  # (5.0 + 3.0) / 2
        assert "email" in stats["channel_distribution"]
        assert "chat" in stats["channel_distribution"]

class TestAIContextCaching:
    """Test caching functionality for AI Context"""
    
    def test_memory_cache_functionality(self, client, setup_test_db, sample_customer_data, sample_context_data):
        """Test that context is properly cached in memory"""
        # Setup customer
        db = TestingSessionLocal()
        customer = CustomerORM(**sample_customer_data)
        db.add(customer)
        db.commit()
        db.close()
        
        # Clear cache to ensure clean test
        memory_cache.delete(f"context_{sample_customer_data['id']}")
        
        # First request should hit database
        response1 = client.get(f"/api/context/customer/{sample_customer_data['id']}")
        assert response1.status_code == 200
        
        # Verify data is now in cache
        cached_data = memory_cache.get(f"context_{sample_customer_data['id']}")
        assert cached_data is not None
        assert cached_data["customer_id"] == sample_customer_data["id"]
        
        # Second request should use cache (we can't directly test this without mocking,
        # but we can verify the cache contains the expected data)
        response2 = client.get(f"/api/context/customer/{sample_customer_data['id']}")
        assert response2.status_code == 200
        assert response1.json() == response2.json()
    
    def test_cache_invalidation_on_update(self, client, setup_test_db, sample_customer_data, sample_context_data):
        """Test that cache is invalidated when context is updated"""
        # Setup customer
        db = TestingSessionLocal()
        customer = CustomerORM(**sample_customer_data)
        db.add(customer)
        db.commit()
        db.close()
        
        # Get context to populate cache
        client.get(f"/api/context/customer/{sample_customer_data['id']}")
        
        # Verify cache is populated
        cached_data = memory_cache.get(f"context_{sample_customer_data['id']}")
        assert cached_data is not None
        
        # Update context
        updated_context = sample_context_data.copy()
        updated_context.context_summary = "Updated cache test summary"
        
        client.post(
            f"/api/context/customer/{sample_customer_data['id']}",
            json=updated_context.dict()
        )
        
        # Verify cache is updated with new data
        updated_cached_data = memory_cache.get(f"context_{sample_customer_data['id']}")
        assert updated_cached_data is not None
        assert updated_cached_data["context_summary"] == "Updated cache test summary"

class TestAIContextJSONStorage:
    """Test JSON file storage functionality"""
    
    @pytest.mark.asyncio
    async def test_json_storage_operations(self, setup_test_db):
        """Test JSON storage save and load operations"""
        customer_id = "test_json_customer"
        test_data = {
            "predicted_needs": [{"need": "billing_support", "confidence": 0.7}],
            "context_summary": "Customer with billing inquiries",
            "ai_insights": {
                "last_updated": datetime.utcnow().isoformat(),
                "context_version": 1
            }
        }
        
        # Test save
        success = await json_storage.save_json("context", customer_id, test_data)
        assert success is True
        
        # Test load
        loaded_data = await json_storage.load_json("context", customer_id)
        assert loaded_data is not None
        assert loaded_data["context_summary"] == test_data["context_summary"]
        assert loaded_data["predicted_needs"] == test_data["predicted_needs"]
        assert "last_updated" in loaded_data  # Added by storage system
        
        # Test delete
        delete_success = await json_storage.delete_json("context", customer_id)
        assert delete_success is True
        
        # Verify deletion
        deleted_data = await json_storage.load_json("context", customer_id)
        assert deleted_data is None

if __name__ == "__main__":
    pytest.main([__file__, "-v"])