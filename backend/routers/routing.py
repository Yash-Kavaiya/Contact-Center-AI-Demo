from fastapi import APIRouter, HTTPException, status
from models import Agent, Customer, Interaction
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

router = APIRouter()

class RoutingCriteria(BaseModel):
    customer_emotional_state: str
    required_skills: List[str] = []
    priority: int = 3
    channel: str
    language_requirement: str = "en"
    preferred_agent_id: Optional[str] = None

class RoutingResult(BaseModel):
    agent_id: str
    confidence: float
    estimated_wait_time: int  # in seconds
    routing_reason: str
    alternative_agents: List[str] = []

class QueueStatus(BaseModel):
    queue_id: str
    queue_name: str
    waiting_interactions: int
    average_wait_time: int
    available_agents: int
    longest_wait_time: int

@router.post("/route", response_model=RoutingResult)
async def route_interaction(interaction_id: str, criteria: RoutingCriteria):
    """Route interaction to best available agent using emotion-aware matching"""
    # TODO: Implement actual routing algorithm
    # For now, return mock routing result
    
    mock_result = RoutingResult(
        agent_id="agent_123",
        confidence=0.87,
        estimated_wait_time=45,
        routing_reason="Best skill match and emotional compatibility",
        alternative_agents=["agent_456", "agent_789"]
    )
    
    return mock_result

@router.get("/queue-status", response_model=List[QueueStatus])
async def get_queue_status():
    """Get current status of all interaction queues"""
    mock_queues = [
        QueueStatus(
            queue_id="general",
            queue_name="General Support",
            waiting_interactions=5,
            average_wait_time=120,
            available_agents=3,
            longest_wait_time=300
        ),
        QueueStatus(
            queue_id="technical",
            queue_name="Technical Support",
            waiting_interactions=2,
            average_wait_time=180,
            available_agents=1,
            longest_wait_time=240
        )
    ]
    
    return mock_queues

@router.get("/predict-wait-time/{queue_id}")
async def predict_wait_time(queue_id: str, priority: int = 3):
    """Predict wait time for new interaction in specific queue"""
    # TODO: Implement ML-based wait time prediction
    
    base_wait_time = 60  # Base wait time in seconds
    priority_multiplier = max(0.5, (6 - priority) / 5)  # Higher priority = lower wait time
    
    predicted_wait = int(base_wait_time * priority_multiplier)
    
    return {
        "queue_id": queue_id,
        "predicted_wait_time": predicted_wait,
        "confidence": 0.75,
        "factors": ["current_queue_length", "agent_availability", "priority_level"]
    }

@router.post("/optimize-routing")
async def optimize_routing(current_load: dict):
    """Optimize agent allocation and routing based on current system load"""
    # TODO: Implement routing optimization algorithm
    
    recommendations = [
        {
            "action": "redistribute_load",
            "description": "Move 2 agents from general queue to technical queue",
            "expected_improvement": "15% reduction in technical queue wait time",
            "confidence": 0.82
        },
        {
            "action": "adjust_priority",
            "description": "Increase priority for interactions waiting >5 minutes",
            "expected_improvement": "Improved customer satisfaction",
            "confidence": 0.90
        }
    ]
    
    return {
        "optimization_recommendations": recommendations,
        "current_efficiency": 0.78,
        "projected_efficiency": 0.85
    }

@router.get("/agent-compatibility/{agent_id}/{customer_id}")
async def get_agent_customer_compatibility(agent_id: str, customer_id: str):
    """Calculate compatibility score between agent and customer"""
    # TODO: Implement actual compatibility calculation
    
    compatibility_score = 0.85
    
    return {
        "agent_id": agent_id,
        "customer_id": customer_id,
        "compatibility_score": compatibility_score,
        "factors": {
            "emotional_compatibility": 0.9,
            "skill_match": 0.8,
            "language_match": 1.0,
            "historical_success": 0.85
        },
        "recommendation": "Highly compatible - recommended pairing"
    }