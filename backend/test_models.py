import pytest
import tempfile
import os
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base
from orm_models import (
    CustomerORM, InteractionORM, AgentORM, TranscriptSegmentORM, 
    AIAssistanceLogORM, CustomerContextORM,
    detect_pii, redact_pii, validate_customer_data, 
    validate_interaction_data, validate_agent_data
)
from models import (
    Customer, CustomerProfile, EmotionalProfile, CustomerPreferences,
    Interaction, InteractionChannel, InteractionStatus, TranscriptSegment,
    Agent, AgentProfile, SkillSet, EmotionalCompatibilityProfile,
    AgentStatus, PerformanceMetrics, WorkloadCapacity
)

# Test database setup
@pytest.fixture
def test_db():
    """Create a temporary test database"""
    db_fd, db_path = tempfile.mkstemp()
    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    session = TestingSessionLocal()
    yield session
    
    session.close()
    engine.dispose()
    os.close(db_fd)
    try:
        os.unlink(db_path)
    except PermissionError:
        # Windows file locking issue - ignore for tests
        pass

class TestPIIDetection:
    """Test PII detection and redaction functionality"""
    
    def test_detect_email_pii(self):
        text = "Please contact me at john.doe@example.com for more information"
        detected = detect_pii(text)
        assert 'email' in detected
    
    def test_detect_phone_pii(self):
        text = "My phone number is (555) 123-4567"
        detected = detect_pii(text)
        assert 'phone' in detected
    
    def test_detect_ssn_pii(self):
        text = "My SSN is 123-45-6789"
        detected = detect_pii(text)
        assert 'ssn' in detected
    
    def test_detect_credit_card_pii(self):
        text = "My card number is 4532 1234 5678 9012"
        detected = detect_pii(text)
        assert 'credit_card' in detected
    
    def test_detect_multiple_pii(self):
        text = "Contact John at john@example.com or call (555) 123-4567"
        detected = detect_pii(text)
        assert 'email' in detected
        assert 'phone' in detected
    
    def test_redact_pii(self):
        text = "Contact john.doe@example.com or call (555) 123-4567"
        redacted = redact_pii(text)
        assert "john.doe@example.com" not in redacted
        assert "(555) 123-4567" not in redacted
        assert "[REDACTED_EMAIL]" in redacted
        assert "[REDACTED_PHONE]" in redacted
    
    def test_no_pii_detection(self):
        text = "This is a normal conversation about weather"
        detected = detect_pii(text)
        assert len(detected) == 0

class TestCustomerValidation:
    """Test customer data validation"""
    
    def test_valid_customer_data(self):
        customer_data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'john.doe@example.com',
            'phone': '(555) 123-4567'
        }
        result = validate_customer_data(customer_data)
        assert result['is_valid'] == True
        assert 'email' in result['pii_detected']
        assert 'phone' in result['pii_detected']
    
    def test_invalid_email_format(self):
        customer_data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'invalid-email',
            'phone': '(555) 123-4567'
        }
        result = validate_customer_data(customer_data)
        assert result['is_valid'] == False
        assert 'Invalid email format' in result['errors']
    
    def test_invalid_phone_format(self):
        customer_data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'email': 'john.doe@example.com',
            'phone': '123'
        }
        result = validate_customer_data(customer_data)
        assert result['is_valid'] == False
        assert 'Invalid phone format' in result['errors']

class TestInteractionValidation:
    """Test interaction data validation"""
    
    def test_valid_interaction_data(self):
        interaction_data = {
            'transcript': [
                {'text': 'Hello, how can I help you?', 'speaker': 'agent'},
                {'text': 'I need help with my account', 'speaker': 'customer'}
            ],
            'sentiment': {
                'overall_sentiment': 0.5
            }
        }
        result = validate_interaction_data(interaction_data)
        assert result['is_valid'] == True
    
    def test_pii_in_transcript(self):
        interaction_data = {
            'transcript': [
                {'text': 'My email is john@example.com', 'speaker': 'customer'},
                {'text': 'Thank you for that information', 'speaker': 'agent'}
            ]
        }
        result = validate_interaction_data(interaction_data)
        assert result['is_valid'] == True
        assert 'email' in result['pii_detected']
    
    def test_invalid_sentiment_score(self):
        interaction_data = {
            'sentiment': {
                'overall_sentiment': 2.0  # Invalid: should be between -1 and 1
            }
        }
        result = validate_interaction_data(interaction_data)
        assert result['is_valid'] == False
        assert 'Sentiment score must be between -1 and 1' in result['errors']

class TestAgentValidation:
    """Test agent data validation"""
    
    def test_valid_agent_data(self):
        agent_data = {
            'email': 'agent@company.com',
            'employee_id': 'EMP001',
            'patience_level': 0.8,
            'empathy_score': 0.7,
            'customer_satisfaction_avg': 4.2
        }
        result = validate_agent_data(agent_data)
        assert result['is_valid'] == True
    
    def test_invalid_employee_id(self):
        agent_data = {
            'employee_id': 'AB'  # Too short
        }
        result = validate_agent_data(agent_data)
        assert result['is_valid'] == False
        assert 'Employee ID must be at least 3 characters' in result['errors']
    
    def test_invalid_performance_metrics(self):
        agent_data = {
            'patience_level': 1.5,  # Invalid: should be between 0 and 1
            'customer_satisfaction_avg': 6.0  # Invalid: should be between 1 and 5
        }
        result = validate_agent_data(agent_data)
        assert result['is_valid'] == False
        assert 'patience_level must be between 0.0 and 1.0' in result['errors']
        assert 'customer_satisfaction_avg must be between 1.0 and 5.0' in result['errors']

class TestSQLAlchemyModels:
    """Test SQLAlchemy ORM models and database operations"""
    
    def test_create_customer(self, test_db):
        customer = CustomerORM(
            id="cust_001",
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com",
            phone="(555) 123-4567",
            lifetime_value=1500.0,
            churn_risk_score=0.2
        )
        test_db.add(customer)
        test_db.commit()
        
        retrieved = test_db.query(CustomerORM).filter(CustomerORM.id == "cust_001").first()
        assert retrieved is not None
        assert retrieved.first_name == "John"
        assert retrieved.email == "john.doe@example.com"
        assert retrieved.lifetime_value == 1500.0
    
    def test_create_agent(self, test_db):
        agent = AgentORM(
            id="agent_001",
            employee_id="EMP001",
            first_name="Jane",
            last_name="Smith",
            email="jane.smith@company.com",
            department="Customer Service",
            hire_date=datetime.utcnow(),
            patience_level=0.8,
            empathy_score=0.9
        )
        test_db.add(agent)
        test_db.commit()
        
        retrieved = test_db.query(AgentORM).filter(AgentORM.id == "agent_001").first()
        assert retrieved is not None
        assert retrieved.employee_id == "EMP001"
        assert retrieved.patience_level == 0.8
    
    def test_create_interaction_with_relationship(self, test_db):
        # Create customer first
        customer = CustomerORM(
            id="cust_002",
            first_name="Alice",
            last_name="Johnson",
            email="alice@example.com"
        )
        test_db.add(customer)
        
        # Create agent
        agent = AgentORM(
            id="agent_002",
            employee_id="EMP002",
            first_name="Bob",
            last_name="Wilson",
            email="bob@company.com",
            department="Support",
            hire_date=datetime.utcnow()
        )
        test_db.add(agent)
        
        # Create interaction
        interaction = InteractionORM(
            id="int_001",
            customer_id="cust_002",
            agent_id="agent_002",
            channel="voice",
            status="active",
            priority=2,
            overall_sentiment=0.3
        )
        test_db.add(interaction)
        test_db.commit()
        
        # Test relationships
        retrieved_interaction = test_db.query(InteractionORM).filter(InteractionORM.id == "int_001").first()
        assert retrieved_interaction is not None
        assert retrieved_interaction.customer.first_name == "Alice"
        assert retrieved_interaction.agent.first_name == "Bob"
    
    def test_transcript_segment_pii_detection(self, test_db):
        # Create interaction first
        customer = CustomerORM(id="cust_003", first_name="Test", last_name="User", email="test@example.com")
        test_db.add(customer)
        
        interaction = InteractionORM(
            id="int_002",
            customer_id="cust_003",
            channel="chat",
            status="active"
        )
        test_db.add(interaction)
        test_db.commit()
        
        # Create transcript segment with PII
        segment = TranscriptSegmentORM(
            interaction_id="int_002",
            timestamp=datetime.utcnow(),
            speaker="customer",
            text="My email is customer@example.com and phone is (555) 987-6543"
        )
        test_db.add(segment)
        test_db.commit()
        
        retrieved = test_db.query(TranscriptSegmentORM).filter(
            TranscriptSegmentORM.interaction_id == "int_002"
        ).first()
        
        assert retrieved.contains_pii == True
        assert 'email' in retrieved.pii_types
        assert 'phone' in retrieved.pii_types
        assert "[REDACTED_EMAIL]" in retrieved.redacted_text
        assert "[REDACTED_PHONE]" in retrieved.redacted_text
    
    def test_customer_context_creation(self, test_db):
        # Create customer first
        customer = CustomerORM(
            id="cust_004",
            first_name="Context",
            last_name="Test",
            email="context@example.com"
        )
        test_db.add(customer)
        
        # Create customer context
        context = CustomerContextORM(
            customer_id="cust_004",
            context_summary="Frequent caller with billing questions",
            predicted_needs=["billing_support", "account_management"],
            last_interaction=datetime.utcnow()
        )
        test_db.add(context)
        test_db.commit()
        
        retrieved = test_db.query(CustomerContextORM).filter(
            CustomerContextORM.customer_id == "cust_004"
        ).first()
        
        assert retrieved is not None
        assert retrieved.context_summary == "Frequent caller with billing questions"
        assert "billing_support" in retrieved.predicted_needs

class TestPydanticModels:
    """Test Pydantic model validation and serialization"""
    
    def test_customer_model_validation(self):
        profile = CustomerProfile(
            first_name="John",
            last_name="Doe",
            email="john@example.com",
            phone="(555) 123-4567"
        )
        
        emotional_profile = EmotionalProfile(
            current_state="calm",
            patience_level=0.7
        )
        
        customer = Customer(
            id="cust_001",
            profile=profile,
            emotional_profile=emotional_profile,
            lifetime_value=2000.0
        )
        
        assert customer.id == "cust_001"
        assert customer.profile.first_name == "John"
        assert customer.emotional_profile.patience_level == 0.7
        assert customer.lifetime_value == 2000.0
    
    def test_interaction_model_validation(self):
        transcript = [
            TranscriptSegment(
                timestamp=datetime.utcnow(),
                speaker="agent",
                text="Hello, how can I help you?",
                confidence=0.95
            )
        ]
        
        interaction = Interaction(
            id="int_001",
            customer_id="cust_001",
            channel=InteractionChannel.VOICE,
            status=InteractionStatus.ACTIVE,
            transcript=transcript,
            priority=2
        )
        
        assert interaction.id == "int_001"
        assert interaction.channel == InteractionChannel.VOICE
        assert len(interaction.transcript) == 1
        assert interaction.transcript[0].speaker == "agent"
    
    def test_agent_model_validation(self):
        profile = AgentProfile(
            first_name="Jane",
            last_name="Smith",
            employee_id="EMP001",
            email="jane@company.com",
            department="Support",
            hire_date=datetime.utcnow()
        )
        
        skills = SkillSet(
            technical_skills=["CRM", "Ticketing"],
            language_skills=["English", "Spanish"],
            skill_levels={"CRM": 0.9, "Spanish": 0.7}
        )
        
        compatibility = EmotionalCompatibilityProfile(
            patience_level=0.8,
            empathy_score=0.9,
            stress_tolerance=0.7
        )
        
        agent = Agent(
            id="agent_001",
            profile=profile,
            skills=skills,
            emotional_compatibility=compatibility,
            current_status=AgentStatus.AVAILABLE
        )
        
        assert agent.id == "agent_001"
        assert agent.profile.employee_id == "EMP001"
        assert agent.skills.skill_levels["CRM"] == 0.9
        assert agent.emotional_compatibility.patience_level == 0.8
        assert agent.current_status == AgentStatus.AVAILABLE

if __name__ == "__main__":
    pytest.main([__file__])

class TestInteractionAnalyticsStorage:
    """Test interaction analytics storage functionality"""
    
    @pytest.fixture
    def temp_storage(self):
        """Create temporary storage for testing"""
        import tempfile
        import shutil
        
        temp_dir = tempfile.mkdtemp()
        from storage import JSONStorage, InteractionAnalyticsStorage
        
        json_storage = JSONStorage(temp_dir)
        analytics_storage = InteractionAnalyticsStorage(json_storage)
        
        yield analytics_storage
        
        # Cleanup
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    @pytest.mark.asyncio
    async def test_save_interaction_metrics(self, temp_storage):
        """Test saving interaction metrics"""
        metrics = {
            "channel": "voice",
            "duration": 300,
            "sentiment_score": 0.7,
            "is_resolved": True,
            "agent_id": "agent_001"
        }
        
        result = await temp_storage.save_interaction_metrics("int_001", metrics)
        assert result == True
    
    @pytest.mark.asyncio
    async def test_get_interaction_analytics(self, temp_storage):
        """Test retrieving interaction analytics"""
        # First save some metrics
        metrics = {
            "channel": "chat",
            "duration": 180,
            "sentiment_score": 0.5,
            "is_resolved": False
        }
        
        await temp_storage.save_interaction_metrics("int_002", metrics)
        
        # Retrieve daily analytics
        today = datetime.utcnow().strftime("%Y-%m-%d")
        analytics = await temp_storage.get_interaction_analytics("daily", today)
        
        assert analytics is not None
        assert "interactions" in analytics
        assert len(analytics["interactions"]) >= 1
        assert analytics["interactions"][0]["interaction_id"] == "int_002"
    
    @pytest.mark.asyncio
    async def test_save_sentiment_timeline(self, temp_storage):
        """Test saving sentiment timeline"""
        sentiment_data = [
            {"timestamp": "2024-01-01T10:00:00", "sentiment": 0.2, "confidence": 0.8},
            {"timestamp": "2024-01-01T10:05:00", "sentiment": 0.6, "confidence": 0.9},
            {"timestamp": "2024-01-01T10:10:00", "sentiment": 0.8, "confidence": 0.85}
        ]
        
        result = await temp_storage.save_sentiment_timeline("int_003", sentiment_data)
        assert result == True
        
        # Retrieve sentiment timeline
        timeline = await temp_storage.get_sentiment_timeline("int_003")
        assert timeline is not None
        assert timeline["interaction_id"] == "int_003"
        assert len(timeline["timeline"]) == 3
    
    @pytest.mark.asyncio
    async def test_save_transcript_analytics(self, temp_storage):
        """Test saving transcript analytics"""
        transcript_data = {
            "word_frequency": {"hello": 3, "help": 5, "problem": 2},
            "key_topics": ["billing", "account_issue"],
            "conversation_flow": ["greeting", "problem_identification", "resolution"],
            "pii_detected": ["email", "phone"],
            "compliance_flags": []
        }
        
        result = await temp_storage.save_transcript_analytics("int_004", transcript_data)
        assert result == True
    
    @pytest.mark.asyncio
    async def test_aggregate_daily_metrics(self, temp_storage):
        """Test daily metrics aggregation"""
        # Save multiple interactions
        interactions = [
            {"channel": "voice", "sentiment_score": 0.8, "is_resolved": True},
            {"channel": "chat", "sentiment_score": 0.6, "is_resolved": True},
            {"channel": "voice", "sentiment_score": 0.4, "is_resolved": False}
        ]
        
        for i, metrics in enumerate(interactions):
            await temp_storage.save_interaction_metrics(f"int_00{i+5}", metrics)
        
        # Aggregate metrics
        today = datetime.utcnow().strftime("%Y-%m-%d")
        aggregated = await temp_storage.aggregate_daily_metrics(today)
        
        assert "total_interactions" in aggregated
        assert "channel_distribution" in aggregated
        assert "average_sentiment" in aggregated
        assert "resolution_rate" in aggregated
        assert aggregated["total_interactions"] >= 3

class TestRealTimeInteractionCache:
    """Test real-time interaction cache functionality"""
    
    @pytest.fixture
    def cache_instance(self):
        """Create cache instance for testing"""
        from storage import MemoryCache, RealTimeInteractionCache
        memory_cache = MemoryCache()
        return RealTimeInteractionCache(memory_cache)
    
    def test_start_interaction(self, cache_instance):
        """Test starting a new interaction"""
        interaction_data = {
            "customer_id": "cust_001",
            "agent_id": "agent_001",
            "channel": "voice"
        }
        
        cache_instance.start_interaction("int_001", interaction_data)
        
        active = cache_instance.get_active_interaction("int_001")
        assert active is not None
        assert active["customer_id"] == "cust_001"
        assert "start_time" in active
        assert "transcript_segments" in active
    
    def test_update_interaction(self, cache_instance):
        """Test updating an active interaction"""
        # Start interaction first
        interaction_data = {"customer_id": "cust_002", "channel": "chat"}
        cache_instance.start_interaction("int_002", interaction_data)
        
        # Update interaction
        update_data = {"status": "in_progress", "priority": 2}
        result = cache_instance.update_interaction("int_002", update_data)
        
        assert result == True
        
        active = cache_instance.get_active_interaction("int_002")
        assert active["status"] == "in_progress"
        assert active["priority"] == 2
    
    def test_add_transcript_segment(self, cache_instance):
        """Test adding transcript segments"""
        # Start interaction
        interaction_data = {"customer_id": "cust_003", "channel": "voice"}
        cache_instance.start_interaction("int_003", interaction_data)
        
        # Add transcript segment
        segment = {"speaker": "customer", "text": "I need help with my account", "confidence": 0.95}
        result = cache_instance.add_transcript_segment("int_003", segment)
        
        assert result == True
        
        active = cache_instance.get_active_interaction("int_003")
        assert len(active["transcript_segments"]) == 1
        assert active["transcript_segments"][0]["speaker"] == "customer"
    
    def test_add_sentiment_update(self, cache_instance):
        """Test adding sentiment updates"""
        # Start interaction
        interaction_data = {"customer_id": "cust_004", "channel": "chat"}
        cache_instance.start_interaction("int_004", interaction_data)
        
        # Add sentiment update
        sentiment = {"overall_sentiment": 0.6, "emotional_state": "neutral", "confidence": 0.8}
        result = cache_instance.add_sentiment_update("int_004", sentiment)
        
        assert result == True
        
        active = cache_instance.get_active_interaction("int_004")
        assert len(active["sentiment_history"]) == 1
        assert active["sentiment_history"][0]["overall_sentiment"] == 0.6
    
    def test_end_interaction(self, cache_instance):
        """Test ending an interaction"""
        # Start interaction
        interaction_data = {"customer_id": "cust_005", "channel": "email"}
        cache_instance.start_interaction("int_005", interaction_data)
        
        # End interaction
        final_data = cache_instance.end_interaction("int_005")
        
        assert final_data is not None
        assert "end_time" in final_data
        assert final_data["customer_id"] == "cust_005"
        
        # Verify it's no longer active
        active = cache_instance.get_active_interaction("int_005")
        assert active is None
    
    def test_get_all_active_interactions(self, cache_instance):
        """Test getting all active interactions"""
        # Start multiple interactions
        interactions = [
            {"customer_id": "cust_006", "channel": "voice"},
            {"customer_id": "cust_007", "channel": "chat"},
            {"customer_id": "cust_008", "channel": "email"}
        ]
        
        for i, data in enumerate(interactions):
            cache_instance.start_interaction(f"int_00{i+6}", data)
        
        all_active = cache_instance.get_all_active_interactions()
        assert len(all_active) == 3
        assert "int_006" in all_active
        assert "int_007" in all_active
        assert "int_008" in all_active

class TestInteractionModelsIntegration:
    """Test integration between Pydantic models and storage systems"""
    
    @pytest.mark.asyncio
    async def test_interaction_to_analytics_flow(self):
        """Test complete flow from Pydantic model to analytics storage"""
        from storage import JSONStorage, InteractionAnalyticsStorage
        import tempfile
        import shutil
        
        # Create temporary storage
        temp_dir = tempfile.mkdtemp()
        json_storage = JSONStorage(temp_dir)
        analytics_storage = InteractionAnalyticsStorage(json_storage)
        
        try:
            # Create Pydantic interaction model
            transcript = [
                TranscriptSegment(
                    timestamp=datetime.utcnow(),
                    speaker="customer",
                    text="I'm having trouble with my billing",
                    confidence=0.95,
                    sentiment_score=0.3
                ),
                TranscriptSegment(
                    timestamp=datetime.utcnow(),
                    speaker="agent",
                    text="I can help you with that",
                    confidence=0.98,
                    sentiment_score=0.8
                )
            ]
            
            interaction = Interaction(
                id="int_integration_001",
                customer_id="cust_001",
                channel=InteractionChannel.VOICE,
                status=InteractionStatus.ACTIVE,
                transcript=transcript,
                priority=2
            )
            
            # Convert to analytics metrics
            metrics = {
                "channel": interaction.channel.value,
                "status": interaction.status.value,
                "priority": interaction.priority,
                "transcript_length": len(interaction.transcript),
                "average_sentiment": sum(seg.sentiment_score for seg in interaction.transcript if seg.sentiment_score) / len([seg for seg in interaction.transcript if seg.sentiment_score])
            }
            
            # Save to analytics
            result = await analytics_storage.save_interaction_metrics(interaction.id, metrics)
            assert result == True
            
            # Retrieve and verify
            today = datetime.utcnow().strftime("%Y-%m-%d")
            analytics = await analytics_storage.get_interaction_analytics("daily", today)
            
            assert analytics is not None
            assert len(analytics["interactions"]) >= 1
            
            # Find our interaction
            our_interaction = None
            for stored_interaction in analytics["interactions"]:
                if stored_interaction["interaction_id"] == interaction.id:
                    our_interaction = stored_interaction
                    break
            
            assert our_interaction is not None
            assert our_interaction["metrics"]["channel"] == "voice"
            assert our_interaction["metrics"]["priority"] == 2
        
        finally:
            # Cleanup
            shutil.rmtree(temp_dir, ignore_errors=True)

class TestAgentStatusCache:
    """Test agent status cache functionality"""
    
    @pytest.fixture
    def agent_cache(self):
        """Create agent cache instance for testing"""
        from storage import MemoryCache, AgentStatusCache
        memory_cache = MemoryCache()
        return AgentStatusCache(memory_cache)
    
    def test_update_agent_status(self, agent_cache):
        """Test updating agent status"""
        result = agent_cache.update_agent_status("agent_001", "available", {"location": "office"})
        assert result == True
        
        status = agent_cache.get_agent_status("agent_001")
        assert status is not None
        assert status["status"] == "available"
        assert status["additional_data"]["location"] == "office"
    
    def test_get_available_agents(self, agent_cache):
        """Test getting available agents"""
        # Set up multiple agents
        agent_cache.update_agent_status("agent_001", "available")
        agent_cache.update_agent_status("agent_002", "busy")
        agent_cache.update_agent_status("agent_003", "available")
        
        available = agent_cache.get_available_agents()
        assert len(available) == 2
        agent_ids = [agent["agent_id"] for agent in available]
        assert "agent_001" in agent_ids
        assert "agent_003" in agent_ids
        assert "agent_002" not in agent_ids
    
    def test_get_available_agents_with_skills(self, agent_cache):
        """Test getting available agents filtered by skills"""
        # Set up agents with skills
        agent_cache.update_agent_status("agent_001", "available")
        agent_cache.update_agent_skills("agent_001", {"billing": 0.9, "technical": 0.7})
        
        agent_cache.update_agent_status("agent_002", "available")
        agent_cache.update_agent_skills("agent_002", {"sales": 0.8, "support": 0.6})
        
        # Test skill filtering
        billing_agents = agent_cache.get_available_agents(required_skills=["billing"])
        assert len(billing_agents) == 1
        assert billing_agents[0]["agent_id"] == "agent_001"
        
        sales_agents = agent_cache.get_available_agents(required_skills=["sales"])
        assert len(sales_agents) == 1
        assert sales_agents[0]["agent_id"] == "agent_002"
    
    def test_update_emotional_compatibility(self, agent_cache):
        """Test updating emotional compatibility profiles"""
        compatibility = {
            "patience_level": 0.8,
            "empathy_score": 0.9,
            "stress_tolerance": 0.7
        }
        
        result = agent_cache.update_emotional_compatibility("agent_001", compatibility)
        assert result == True
        
        retrieved = agent_cache.get_emotional_compatibility("agent_001")
        assert retrieved["patience_level"] == 0.8
        assert retrieved["empathy_score"] == 0.9
    
    def test_assign_and_complete_interaction(self, agent_cache):
        """Test assigning and completing interactions"""
        # Set up agent
        agent_cache.update_agent_status("agent_001", "available")
        
        # Assign interaction
        result = agent_cache.assign_interaction("agent_001", "int_001")
        assert result == True
        
        # Check agent is now busy
        status = agent_cache.get_agent_status("agent_001")
        assert status["status"] == "busy"
        
        # Check workload
        workload = agent_cache.get_agent_workload("agent_001")
        assert workload["current_interactions"] == 1
        assert workload["interactions"][0]["interaction_id"] == "int_001"
        
        # Complete interaction
        result = agent_cache.complete_interaction("agent_001", "int_001")
        assert result == True
        
        # Check agent is available again
        status = agent_cache.get_agent_status("agent_001")
        assert status["status"] == "available"
        
        workload = agent_cache.get_agent_workload("agent_001")
        assert workload["current_interactions"] == 0

class TestRoutingEngine:
    """Test routing engine functionality"""
    
    @pytest.fixture
    def routing_setup(self):
        """Set up routing engine with test data"""
        from storage import MemoryCache, AgentStatusCache, RoutingEngine
        
        memory_cache = MemoryCache()
        agent_cache = AgentStatusCache(memory_cache)
        routing_engine = RoutingEngine(agent_cache)
        
        # Set up test agents
        agent_cache.update_agent_status("agent_001", "available")
        agent_cache.update_agent_skills("agent_001", {"billing": 0.9, "technical": 0.8})
        agent_cache.update_emotional_compatibility("agent_001", {
            "patience_level": 0.8,
            "empathy_score": 0.7,
            "language_skills": ["en", "es"]
        })
        
        agent_cache.update_agent_status("agent_002", "available")
        agent_cache.update_agent_skills("agent_002", {"sales": 0.9, "support": 0.7})
        agent_cache.update_emotional_compatibility("agent_002", {
            "patience_level": 0.6,
            "empathy_score": 0.9,
            "language_skills": ["en"]
        })
        
        return routing_engine, agent_cache
    
    def test_calculate_compatibility_score(self, routing_setup):
        """Test compatibility score calculation"""
        routing_engine, agent_cache = routing_setup
        
        customer_profile = {
            "emotional_state": "frustrated",
            "preferred_language": "en",
            "required_skills": ["billing"]
        }
        
        agent_profile = {
            "agent_id": "agent_001",
            "patience_level": 0.8,
            "empathy_score": 0.7,
            "language_skills": ["en", "es"],
            "skills": {"billing": 0.9, "technical": 0.8}
        }
        
        score = routing_engine.calculate_compatibility_score(customer_profile, agent_profile)
        assert 0.0 <= score <= 1.0
        assert score > 0.5  # Should be a good match
    
    def test_find_best_agent(self, routing_setup):
        """Test finding the best agent for a customer"""
        routing_engine, agent_cache = routing_setup
        
        customer_profile = {
            "emotional_state": "frustrated",
            "preferred_language": "en",
            "required_skills": ["billing"]
        }
        
        interaction_details = {
            "interaction_id": "int_001",
            "channel": "voice",
            "priority": 4,
            "required_skills": ["billing"]
        }
        
        best_agent = routing_engine.find_best_agent(customer_profile, interaction_details)
        
        assert best_agent is not None
        assert best_agent["agent_id"] == "agent_001"  # Should match billing skill
        assert "compatibility_score" in best_agent
        assert "adjusted_score" in best_agent
    
    def test_route_interaction_success(self, routing_setup):
        """Test successful interaction routing"""
        routing_engine, agent_cache = routing_setup
        
        customer_profile = {
            "emotional_state": "calm",
            "preferred_language": "en"
        }
        
        interaction_details = {
            "interaction_id": "int_002",
            "channel": "chat",
            "priority": 3
        }
        
        result = routing_engine.route_interaction(customer_profile, interaction_details)
        
        assert result["success"] == True
        assert "agent_id" in result
        assert "compatibility_score" in result
        assert result["estimated_wait_time"] == 0
    
    def test_route_interaction_no_agents(self, routing_setup):
        """Test routing when no agents are available"""
        routing_engine, agent_cache = routing_setup
        
        # Make all agents busy
        agent_cache.update_agent_status("agent_001", "busy")
        agent_cache.update_agent_status("agent_002", "busy")
        
        customer_profile = {"emotional_state": "calm"}
        interaction_details = {
            "interaction_id": "int_003",
            "channel": "voice",
            "priority": 3
        }
        
        result = routing_engine.route_interaction(customer_profile, interaction_details)
        
        assert result["success"] == False
        assert result["reason"] == "No available agents"
        assert "estimated_wait_time" in result
        assert result["estimated_wait_time"] > 0
    
    def test_estimate_wait_time(self, routing_setup):
        """Test wait time estimation"""
        routing_engine, agent_cache = routing_setup
        
        interaction_details = {
            "channel": "voice",
            "priority": 3
        }
        
        wait_time = routing_engine.estimate_wait_time(interaction_details)
        assert wait_time >= 30  # Minimum wait time
        assert isinstance(wait_time, int)
        
        # Test high priority
        high_priority_details = {
            "channel": "voice",
            "priority": 5
        }
        
        high_priority_wait = routing_engine.estimate_wait_time(high_priority_details)
        assert high_priority_wait < wait_time  # Should be shorter for high priority
    
    def test_update_agent_performance(self, routing_setup):
        """Test updating agent performance metrics"""
        routing_engine, agent_cache = routing_setup
        
        performance_data = {
            "customer_satisfaction_avg": 4.5,
            "first_call_resolution_rate": 0.85,
            "average_handle_time": 300
        }
        
        result = routing_engine.update_agent_performance("agent_001", performance_data)
        assert result == True
        
        # Performance should affect future routing decisions
        assert "agent_001" in routing_engine.performance_metrics
        assert routing_engine.performance_metrics["agent_001"]["customer_satisfaction_avg"] == 4.5
    
    def test_get_routing_analytics(self, routing_setup):
        """Test routing analytics generation"""
        routing_engine, agent_cache = routing_setup
        
        # Perform some routing operations
        customer_profile = {"emotional_state": "calm"}
        interaction_details = {
            "interaction_id": "int_004",
            "channel": "chat",
            "priority": 3
        }
        
        routing_engine.route_interaction(customer_profile, interaction_details)
        
        analytics = routing_engine.get_routing_analytics()
        
        assert "total_interactions_routed" in analytics
        assert "successful_routes" in analytics
        assert "routing_success_rate" in analytics
        assert "average_compatibility_score" in analytics
        assert "agent_utilization" in analytics
        assert analytics["total_interactions_routed"] >= 1

class TestAgentMatchingIntegration:
    """Test integration between agent models and routing logic"""
    
    def test_end_to_end_agent_routing(self):
        """Test complete agent routing workflow"""
        from storage import MemoryCache, AgentStatusCache, RoutingEngine
        
        # Set up system
        memory_cache = MemoryCache()
        agent_cache = AgentStatusCache(memory_cache)
        routing_engine = RoutingEngine(agent_cache)
        
        # Create agents with different profiles
        agents = [
            {
                "id": "agent_billing",
                "skills": {"billing": 0.95, "account_management": 0.8},
                "emotional": {"patience_level": 0.9, "empathy_score": 0.8},
                "languages": ["en"]
            },
            {
                "id": "agent_technical",
                "skills": {"technical_support": 0.9, "troubleshooting": 0.85},
                "emotional": {"patience_level": 0.7, "empathy_score": 0.6},
                "languages": ["en", "es"]
            },
            {
                "id": "agent_sales",
                "skills": {"sales": 0.9, "upselling": 0.8},
                "emotional": {"patience_level": 0.6, "empathy_score": 0.9},
                "languages": ["en"]
            }
        ]
        
        # Set up agents in cache
        for agent in agents:
            agent_cache.update_agent_status(agent["id"], "available")
            agent_cache.update_agent_skills(agent["id"], agent["skills"])
            agent_cache.update_emotional_compatibility(agent["id"], {
                **agent["emotional"],
                "language_skills": agent["languages"]
            })
        
        # Test different customer scenarios
        scenarios = [
            {
                "customer": {
                    "emotional_state": "frustrated",
                    "preferred_language": "en",
                    "issue_type": "billing"
                },
                "interaction": {
                    "interaction_id": "int_billing_001",
                    "channel": "voice",
                    "priority": 4,
                    "required_skills": ["billing"]
                },
                "expected_agent": "agent_billing"
            },
            {
                "customer": {
                    "emotional_state": "confused",
                    "preferred_language": "es",
                    "issue_type": "technical"
                },
                "interaction": {
                    "interaction_id": "int_tech_001",
                    "channel": "chat",
                    "priority": 3,
                    "required_skills": ["technical_support"]
                },
                "expected_agent": "agent_technical"  # Only one with Spanish
            },
            {
                "customer": {
                    "emotional_state": "excited",
                    "preferred_language": "en",
                    "issue_type": "sales"
                },
                "interaction": {
                    "interaction_id": "int_sales_001",
                    "channel": "voice",
                    "priority": 2,
                    "required_skills": ["sales"]
                },
                "expected_agent": "agent_sales"
            }
        ]
        
        # Test each scenario
        for scenario in scenarios:
            result = routing_engine.route_interaction(
                scenario["customer"], 
                scenario["interaction"]
            )
            
            assert result["success"] == True
            assert result["agent_id"] == scenario["expected_agent"]
            assert result["compatibility_score"] > 0.0
            
            # Verify agent is now busy
            agent_status = agent_cache.get_agent_status(result["agent_id"])
            assert agent_status["status"] == "busy"
            
            # Complete the interaction
            agent_cache.complete_interaction(result["agent_id"], scenario["interaction"]["interaction_id"])
            
            # Verify agent is available again
            agent_status = agent_cache.get_agent_status(result["agent_id"])
            assert agent_status["status"] == "available"
        
        # Test analytics
        analytics = routing_engine.get_routing_analytics()
        assert analytics["total_interactions_routed"] == 3
        assert analytics["successful_routes"] == 3
        assert analytics["routing_success_rate"] == 1.0
    
    def test_agent_overload_handling(self):
        """Test handling of agent overload scenarios"""
        from storage import MemoryCache, AgentStatusCache, RoutingEngine
        
        memory_cache = MemoryCache()
        agent_cache = AgentStatusCache(memory_cache)
        routing_engine = RoutingEngine(agent_cache)
        
        # Set up single agent
        agent_cache.update_agent_status("agent_001", "available")
        agent_cache.update_agent_skills("agent_001", {"general": 0.8})
        agent_cache.update_emotional_compatibility("agent_001", {
            "patience_level": 0.7,
            "empathy_score": 0.7
        })
        
        # Assign multiple interactions
        interactions = [f"int_00{i}" for i in range(5)]
        
        for interaction_id in interactions:
            customer_profile = {"emotional_state": "calm"}
            interaction_details = {
                "interaction_id": interaction_id,
                "channel": "chat",
                "priority": 3
            }
            
            result = routing_engine.route_interaction(customer_profile, interaction_details)
            
            if interaction_id == "int_000":
                # First interaction should succeed
                assert result["success"] == True
                assert result["agent_id"] == "agent_001"
            else:
                # Subsequent interactions should still route but with penalties
                if result["success"]:
                    # Check that compatibility score is adjusted for workload
                    workload = agent_cache.get_agent_workload("agent_001")
                    assert workload["current_interactions"] > 0
        
        # Verify agent utilization
        analytics = routing_engine.get_routing_analytics()
        assert analytics["agent_utilization"]["utilization_rate"] > 0