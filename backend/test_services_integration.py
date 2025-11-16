"""
Integration Tests for Contact Center AI Services
Tests the integration of all services together
"""

import pytest
import asyncio
from datetime import datetime, timedelta
from services.sentiment_service import get_sentiment_analyzer, analyze_sentiment
from services.routing_service import get_router
from services.quality_service import get_quality_engine
from services.analytics_service import get_analytics_engine
from services.workforce_service import get_workforce_engine


class TestSentimentService:
    """Test Sentiment Analysis Service"""

    def test_analyze_positive_sentiment(self):
        """Test positive sentiment detection"""
        analyzer = get_sentiment_analyzer()
        result = analyzer.analyze_text("I love this service! You guys are amazing!")

        assert result.sentiment_score > 0.5
        assert result.emotion.value in ["satisfied", "excited"]
        assert result.confidence > 0.5
        assert result.escalation_risk < 0.3

    def test_analyze_negative_sentiment(self):
        """Test negative sentiment detection"""
        analyzer = get_sentiment_analyzer()
        result = analyzer.analyze_text("This is terrible! I want to cancel my account!")

        assert result.sentiment_score < 0
        assert result.emotion.value in ["angry", "frustrated"]
        assert result.escalation_risk > 0.5

    def test_analyze_conversation(self):
        """Test conversation sentiment analysis"""
        analyzer = get_sentiment_analyzer()
        messages = [
            {"speaker": "customer", "text": "I need help with my account"},
            {"speaker": "agent", "text": "I'd be happy to help you"},
            {"speaker": "customer", "text": "This is frustrating, it's not working"}
        ]

        result = analyzer.analyze_conversation(messages)

        assert "overall_sentiment" in result
        assert "dominant_emotion" in result
        assert "risk_level" in result
        assert result["risk_level"] in ["low", "medium", "high"]


class TestRoutingService:
    """Test Intelligent Routing Service"""

    def test_emotion_aware_routing(self):
        """Test emotion-aware routing algorithm"""
        router = get_router()

        available_agents = [
            {
                "id": "agent_001",
                "skills": {
                    "technical_skills": ["billing", "technical_support"],
                    "language_skills": ["en"],
                    "skill_levels": {"billing": 0.9, "technical_support": 0.8}
                },
                "emotional_profile": {
                    "patience_level": 0.9,
                    "empathy_score": 0.85,
                    "stress_tolerance": 0.8
                },
                "current_interactions": 0,
                "max_interactions": 5,
                "preferred_channels": ["voice", "chat"],
                "performance_metrics": {
                    "first_call_resolution_rate": 0.85,
                    "customer_satisfaction_avg": 4.2,
                    "quality_score_avg": 88.0
                }
            },
            {
                "id": "agent_002",
                "skills": {
                    "technical_skills": ["sales"],
                    "language_skills": ["en"],
                    "skill_levels": {"sales": 0.7}
                },
                "emotional_profile": {
                    "patience_level": 0.6,
                    "empathy_score": 0.7,
                    "stress_tolerance": 0.6
                },
                "current_interactions": 2,
                "max_interactions": 5,
                "preferred_channels": ["chat"],
                "performance_metrics": {
                    "first_call_resolution_rate": 0.75,
                    "customer_satisfaction_avg": 3.8,
                    "quality_score_avg": 82.0
                }
            }
        ]

        result = router.route_interaction(
            customer_id="cust_001",
            required_skills=["billing"],
            customer_emotion="frustrated",
            customer_patience_level=0.3,
            priority=4,
            channel="voice",
            available_agents=available_agents
        )

        assert result is not None
        assert result.agent_id == "agent_001"  # Better match for frustrated customer
        assert result.overall_score > 0.5
        assert result.estimated_wait_time >= 0

    def test_skill_based_routing(self):
        """Test pure skill-based routing"""
        router = get_router()

        agents = [
            {"id": "agent_001", "skills": {"technical_skills": ["java", "python"]}},
            {"id": "agent_002", "skills": {"technical_skills": ["javascript"]}}
        ]

        result = router._skill_based_routing(["python"], agents)

        assert result is not None
        assert result.agent_id == "agent_001"


class TestQualityService:
    """Test Quality Management Service"""

    def test_score_interaction(self):
        """Test interaction quality scoring"""
        quality_engine = get_quality_engine()

        transcript = [
            {"speaker": "agent", "text": "Hello, thank you for calling. My name is Sarah, how can I help you today?", "timestamp": datetime.utcnow()},
            {"speaker": "customer", "text": "I need help with my account", "timestamp": datetime.utcnow()},
            {"speaker": "agent", "text": "I understand your concern. Let me help you with that.", "timestamp": datetime.utcnow()},
            {"speaker": "agent", "text": "I've resolved the issue for you.", "timestamp": datetime.utcnow()},
            {"speaker": "agent", "text": "Is there anything else I can help you with today?", "timestamp": datetime.utcnow()}
        ]

        result = quality_engine.score_interaction(
            interaction_id="int_001",
            transcript=transcript,
            duration_seconds=300,
            customer_satisfaction=4.5,
            is_resolved=True
        )

        assert result.overall_score >= 0
        assert result.overall_score <= 100
        assert result.compliance_score >= 0
        assert len(result.areas_for_improvement) > 0
        assert len(result.coaching_recommendations) > 0

    def test_compliance_check(self):
        """Test compliance violation detection"""
        quality_engine = get_quality_engine()

        # Missing greeting
        transcript = [
            {"speaker": "agent", "text": "What do you need?", "timestamp": datetime.utcnow()},
            {"speaker": "customer", "text": "I need help", "timestamp": datetime.utcnow()}
        ]

        is_compliant, violations = quality_engine.check_compliance(
            transcript,
            {"contains_pii": False, "was_escalated": False}
        )

        assert not is_compliant or len(violations) > 0  # Should have violations

    def test_generate_coaching(self):
        """Test coaching recommendation generation"""
        quality_engine = get_quality_engine()

        # Create some low scores
        from services.quality_service import QualityScore as QualityScoreResult

        low_scores = [
            QualityScoreResult(
                interaction_id="int_001",
                overall_score=65.0,
                compliance_score=70.0,
                customer_satisfaction_score=60.0,
                resolution_effectiveness=65.0,
                communication_quality=65.0,
                areas_for_improvement=[],
                coaching_recommendations=[]
            )
        ] * 3

        recommendations = quality_engine.generate_agent_coaching(
            agent_id="agent_001",
            recent_scores=low_scores,
            performance_metrics={}
        )

        assert len(recommendations) > 0
        assert all(hasattr(r, "priority") for r in recommendations)


class TestAnalyticsService:
    """Test Analytics and ML Service"""

    def test_churn_prediction(self):
        """Test customer churn prediction"""
        analytics_engine = get_analytics_engine()

        interactions = [
            {"start_time": datetime.utcnow() - timedelta(days=i)}
            for i in range(10)
        ]

        result = analytics_engine.predict_churn(
            customer_id="cust_001",
            interaction_history=interactions,
            satisfaction_scores=[4.0, 3.8, 3.5, 3.0, 2.5],
            lifetime_value=2500.0,
            last_interaction_days=45,
            complaint_count=2
        )

        assert 0.0 <= result.churn_probability <= 1.0
        assert result.risk_level in ["low", "medium", "high", "critical"]
        assert result.confidence > 0
        assert len(result.intervention_recommendations) > 0

    def test_clv_prediction(self):
        """Test customer lifetime value prediction"""
        analytics_engine = get_analytics_engine()

        interactions = [{"start_time": datetime.utcnow()} for _ in range(10)]

        result = analytics_engine.predict_customer_lifetime_value(
            customer_id="cust_001",
            interaction_history=interactions,
            current_value=1000.0,
            satisfaction_avg=4.2,
            tenure_months=12,
            engagement_score=0.8
        )

        assert result.predicted_clv > 0
        assert result.time_horizon_months == 24
        assert result.segment in ["bronze", "silver", "gold", "platinum"]
        assert 0.0 <= result.confidence <= 1.0

    def test_demand_forecast(self):
        """Test demand forecasting"""
        analytics_engine = get_analytics_engine()

        # Create historical volumes
        historical = [
            (datetime.utcnow() - timedelta(days=i, hours=h), 10 + i % 5)
            for i in range(14)
            for h in range(24)
        ]

        forecast_date = datetime.utcnow() + timedelta(days=1)

        result = analytics_engine.forecast_demand(
            historical_volumes=historical,
            forecast_date=forecast_date
        )

        assert result.predicted_volume > 0
        assert result.confidence_interval_lower <= result.predicted_volume
        assert result.predicted_volume <= result.confidence_interval_upper
        assert 0.0 <= result.confidence <= 1.0


class TestWorkforceService:
    """Test Workforce Management Service"""

    def test_staffing_forecast(self):
        """Test staffing requirement forecasting"""
        workforce_engine = get_workforce_engine()

        historical_volumes = [
            (datetime.utcnow() - timedelta(days=i, hours=h), 10 + (h % 8))
            for i in range(7)
            for h in range(9, 18)  # Business hours
        ]

        forecast_start = datetime.utcnow().replace(hour=9, minute=0, second=0, microsecond=0)
        forecast_end = forecast_start + timedelta(hours=8)

        requirements = workforce_engine.forecast_staffing_requirements(
            forecast_start=forecast_start,
            forecast_end=forecast_end,
            historical_volumes=historical_volumes,
            average_handle_time=300,
            interval_minutes=30
        )

        assert len(requirements) > 0
        assert all(r.required_agents > 0 for r in requirements)
        assert all(0.0 <= r.confidence <= 1.0 for r in requirements)

    def test_schedule_optimization(self):
        """Test schedule optimization"""
        workforce_engine = get_workforce_engine()

        # Create staffing requirements
        from services.workforce_service import StaffingRequirement

        start_time = datetime.utcnow().replace(hour=9, minute=0, second=0, microsecond=0)
        requirements = [
            StaffingRequirement(
                datetime_start=start_time + timedelta(hours=i),
                datetime_end=start_time + timedelta(hours=i+1),
                required_agents=5,
                required_skills=[],
                priority=3,
                confidence=0.85
            )
            for i in range(8)
        ]

        available_agents = [
            {
                "id": f"agent_{i:03d}",
                "skills": {"technical_skills": ["support"]},
                "performance_metrics": {}
            }
            for i in range(10)
        ]

        result = workforce_engine.optimize_schedule(
            staffing_requirements=requirements,
            available_agents=available_agents
        )

        assert result.total_agents > 0
        assert result.total_shifts > 0
        assert 0.0 <= result.coverage_score <= 1.0
        assert 0.0 <= result.cost_efficiency <= 1.0

    def test_adherence_monitoring(self):
        """Test real-time adherence monitoring"""
        workforce_engine = get_workforce_engine()

        from services.workforce_service import AgentSchedule, ShiftType

        now = datetime.utcnow()
        schedule = AgentSchedule(
            agent_id="agent_001",
            shift_date=now.date(),
            shift_type=ShiftType.MORNING,
            start_time=now - timedelta(hours=2),
            end_time=now + timedelta(hours=6),
            break_times=[],
            assigned_skills=[]
        )

        activities = [
            {"start_time": now - timedelta(hours=2), "end_time": now - timedelta(hours=1), "state": "available"},
            {"start_time": now - timedelta(hours=1), "end_time": now, "state": "available"}
        ]

        metrics = workforce_engine.monitor_real_time_adherence(
            agent_id="agent_001",
            current_schedule=schedule,
            actual_activities=activities
        )

        assert metrics.agent_id == "agent_001"
        assert 0.0 <= metrics.adherence_percentage <= 100.0


class TestIntegratedWorkflow:
    """Test integrated workflow across multiple services"""

    @pytest.mark.asyncio
    async def test_complete_interaction_workflow(self):
        """Test complete workflow from interaction to quality scoring"""

        # 1. Analyze sentiment
        sentiment_analyzer = get_sentiment_analyzer()
        customer_message = "I'm really frustrated with this service. Nothing works!"

        sentiment_result = sentiment_analyzer.analyze_text(customer_message)
        assert sentiment_result.emotion.value in ["frustrated", "angry"]

        # 2. Route to appropriate agent
        router = get_router()
        available_agents = [
            {
                "id": "agent_001",
                "skills": {"technical_skills": ["support"], "skill_levels": {"support": 0.9}},
                "emotional_profile": {"patience_level": 0.9, "empathy_score": 0.9, "stress_tolerance": 0.9},
                "current_interactions": 0,
                "max_interactions": 5,
                "preferred_channels": ["voice"],
                "performance_metrics": {"first_call_resolution_rate": 0.9, "customer_satisfaction_avg": 4.5, "quality_score_avg": 90.0}
            }
        ]

        routing_result = router.route_interaction(
            customer_id="cust_001",
            required_skills=["support"],
            customer_emotion=sentiment_result.emotion.value,
            customer_patience_level=0.3,
            priority=4,
            channel="voice",
            available_agents=available_agents
        )

        assert routing_result is not None
        assert routing_result.agent_id == "agent_001"

        # 3. Score interaction quality
        quality_engine = get_quality_engine()
        transcript = [
            {"speaker": "agent", "text": "Hello, my name is Sarah. How can I help you?", "timestamp": datetime.utcnow()},
            {"speaker": "customer", "text": customer_message, "timestamp": datetime.utcnow()},
            {"speaker": "agent", "text": "I understand your frustration. Let me help you right away.", "timestamp": datetime.utcnow()},
            {"speaker": "agent", "text": "I've fixed the issue. Is there anything else?", "timestamp": datetime.utcnow()}
        ]

        quality_result = quality_engine.score_interaction(
            interaction_id="int_001",
            transcript=transcript,
            duration_seconds=300,
            customer_satisfaction=4.0,
            is_resolved=True,
            sentiment_data=sentiment_result.to_dict()
        )

        assert quality_result.overall_score > 0

        # 4. Predict churn risk
        analytics_engine = get_analytics_engine()
        churn_result = analytics_engine.predict_churn(
            customer_id="cust_001",
            interaction_history=[{"start_time": datetime.utcnow()} for _ in range(5)],
            satisfaction_scores=[4.0, 3.8, 3.5],
            lifetime_value=2000.0,
            last_interaction_days=10
        )

        assert 0.0 <= churn_result.churn_probability <= 1.0

        print("\n✓ Complete workflow test passed!")
        print(f"  - Sentiment: {sentiment_result.emotion.value} (score: {sentiment_result.sentiment_score:.2f})")
        print(f"  - Routed to: {routing_result.agent_id} (confidence: {routing_result.overall_score:.2f})")
        print(f"  - Quality score: {quality_result.overall_score:.1f}/100")
        print(f"  - Churn risk: {churn_result.churn_probability:.2%}")


if __name__ == "__main__":
    print("Running Contact Center AI Integration Tests...\n")
    pytest.main([__file__, "-v", "-s"])
