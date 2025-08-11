import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import tempfile
import shutil
from pathlib import Path

from main import app
from database import get_db, Base
from orm_models import CustomerORM, CustomerContextORM
from storage import json_storage, memory_cache

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_simple.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

def test_basic_context_operations():
    """Test basic context storage and retrieval"""
    # Setup
    Base.metadata.create_all(bind=engine)
    
    # Setup test data directory
    test_data_dir = tempfile.mkdtemp()
    original_base_path = json_storage.base_path
    json_storage.base_path = Path(test_data_dir)
    
    # Create subdirectories
    (json_storage.base_path / "context").mkdir(exist_ok=True)
    
    try:
        client = TestClient(app)
        
        # Create a test customer
        db = TestingSessionLocal()
        customer = CustomerORM(
            id="test_customer_simple",
            first_name="John",
            last_name="Doe",
            email="john@example.com",
            phone="+1-555-123-4567"
        )
        db.add(customer)
        db.commit()
        db.close()
        
        # Test GET endpoint (should return basic context)
        response = client.get("/api/context/customer/test_customer_simple")
        print(f"GET Response Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Customer ID: {data.get('customer_id')}")
            print("✓ GET context endpoint working")
        else:
            print(f"GET failed: {response.text}")
        
        # Test context summary endpoint
        summary_response = client.get("/api/context/customer/test_customer_simple/summary")
        print(f"Summary Response Status: {summary_response.status_code}")
        if summary_response.status_code == 200:
            summary_data = summary_response.json()
            print(f"Customer Name: {summary_data.get('customer_profile', {}).get('name')}")
            print("✓ Summary endpoint working")
        else:
            print(f"Summary failed: {summary_response.text}")
            
    finally:
        # Cleanup
        Base.metadata.drop_all(bind=engine)
        json_storage.base_path = original_base_path
        shutil.rmtree(test_data_dir, ignore_errors=True)
        memory_cache.clear_category("general")

if __name__ == "__main__":
    test_basic_context_operations()