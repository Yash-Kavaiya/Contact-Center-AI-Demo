from fastapi import APIRouter, HTTPException, status
from models import Agent, AgentStatus
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, date

router = APIRouter()

class ForecastData(BaseModel):
    date: date
    predicted_volume: int
    confidence: float
    factors: List[str]
    recommended_staffing: int

class ScheduleOptimization(BaseModel):
    agent_id: str
    current_schedule: Dict[str, Any]
    optimized_schedule: Dict[str, Any]
    efficiency_improvement: float
    cost_savings: float

class WorkforceMetrics(BaseModel):
    total_agents: int
    available_agents: int
    utilization_rate: float
    average_handle_time: float
    service_level: float  # % of calls answered within threshold
    abandonment_rate: float
    overtime_hours: float
    cost_per_interaction: float

@router.get("/forecast", response_model=List[ForecastData])
async def get_volume_forecast(days: int = 7):
    """Get AI-driven call volume forecast"""
    # TODO: Implement actual ML forecasting model
    
    mock_forecasts = []
    base_volume = 150
    
    for i in range(days):
        forecast_date = date.today()
        # Add some variation to mock data
        volume_variation = (-20 + (i * 10)) if i < 4 else (20 - ((i-4) * 5))
        predicted_volume = base_volume + volume_variation
        
        mock_forecasts.append(ForecastData(
            date=forecast_date,
            predicted_volume=predicted_volume,
            confidence=0.92 - (i * 0.02),  # Confidence decreases for future dates
            factors=["historical_patterns", "seasonal_trends", "marketing_campaigns"],
            recommended_staffing=max(8, predicted_volume // 20)
        ))
    
    return mock_forecasts

@router.get("/schedule-optimization/{agent_id}", response_model=ScheduleOptimization)
async def optimize_agent_schedule(agent_id: str):
    """Get optimized schedule recommendations for specific agent"""
    # TODO: Implement actual schedule optimization algorithm
    
    current_schedule = {
        "monday": {"start": "09:00", "end": "17:00", "breaks": ["12:00-13:00"]},
        "tuesday": {"start": "09:00", "end": "17:00", "breaks": ["12:00-13:00"]},
        "wednesday": {"start": "09:00", "end": "17:00", "breaks": ["12:00-13:00"]},
        "thursday": {"start": "09:00", "end": "17:00", "breaks": ["12:00-13:00"]},
        "friday": {"start": "09:00", "end": "17:00", "breaks": ["12:00-13:00"]}
    }
    
    optimized_schedule = {
        "monday": {"start": "08:30", "end": "16:30", "breaks": ["12:00-13:00"]},
        "tuesday": {"start": "09:00", "end": "17:00", "breaks": ["12:00-13:00"]},
        "wednesday": {"start": "10:00", "end": "18:00", "breaks": ["13:00-14:00"]},
        "thursday": {"start": "09:00", "end": "17:00", "breaks": ["12:00-13:00"]},
        "friday": {"start": "08:00", "end": "16:00", "breaks": ["11:30-12:30"]}
    }
    
    return ScheduleOptimization(
        agent_id=agent_id,
        current_schedule=current_schedule,
        optimized_schedule=optimized_schedule,
        efficiency_improvement=0.12,  # 12% improvement
        cost_savings=450.0  # Monthly savings in dollars
    )

@router.get("/metrics", response_model=WorkforceMetrics)
async def get_workforce_metrics():
    """Get real-time workforce management metrics"""
    # TODO: Calculate actual metrics from system data
    
    return WorkforceMetrics(
        total_agents=25,
        available_agents=18,
        utilization_rate=0.78,
        average_handle_time=285.5,  # seconds
        service_level=0.85,  # 85% of calls answered within SLA
        abandonment_rate=0.08,  # 8% abandonment rate
        overtime_hours=12.5,
        cost_per_interaction=8.75
    )

@router.get("/agent-status", response_model=List[Dict[str, Any]])
async def get_all_agent_status():
    """Get current status of all agents"""
    # TODO: Get actual agent status from cache/database
    
    mock_agents = [
        {
            "agent_id": "agent_001",
            "name": "John Smith",
            "status": "available",
            "current_interactions": 0,
            "max_capacity": 2,
            "skills": ["general", "technical"],
            "last_interaction_end": "2024-01-15T14:30:00Z"
        },
        {
            "agent_id": "agent_002", 
            "name": "Sarah Johnson",
            "status": "busy",
            "current_interactions": 1,
            "max_capacity": 2,
            "skills": ["general", "billing"],
            "current_interaction_start": "2024-01-15T14:45:00Z"
        },
        {
            "agent_id": "agent_003",
            "name": "Mike Davis",
            "status": "break",
            "current_interactions": 0,
            "max_capacity": 1,
            "skills": ["technical", "escalation"],
            "break_end_time": "2024-01-15T15:15:00Z"
        }
    ]
    
    return mock_agents

@router.post("/schedule-adjustment")
async def suggest_schedule_adjustment(current_load: Dict[str, Any]):
    """Get real-time schedule adjustment recommendations"""
    # TODO: Implement dynamic schedule adjustment algorithm
    
    recommendations = [
        {
            "type": "immediate",
            "action": "extend_shift",
            "agent_ids": ["agent_001", "agent_003"],
            "duration_minutes": 60,
            "reason": "Higher than expected call volume",
            "impact": "Reduce wait times by 25%"
        },
        {
            "type": "next_hour",
            "action": "call_in_backup",
            "agent_ids": ["agent_backup_001"],
            "reason": "Predicted volume spike at 4 PM",
            "impact": "Maintain service level above 80%"
        }
    ]
    
    return {
        "current_load_analysis": {
            "volume_vs_forecast": 1.15,  # 15% higher than forecast
            "service_level": 0.72,  # Below target of 0.80
            "average_wait_time": 145  # seconds
        },
        "recommendations": recommendations,
        "urgency": "medium"
    }

@router.get("/performance-analytics/{agent_id}")
async def get_agent_performance_analytics(agent_id: str, days: int = 30):
    """Get detailed performance analytics for specific agent"""
    # TODO: Calculate actual performance metrics
    
    return {
        "agent_id": agent_id,
        "period_days": days,
        "metrics": {
            "total_interactions": 145,
            "average_handle_time": 275.5,
            "first_call_resolution_rate": 0.82,
            "customer_satisfaction_avg": 4.2,
            "utilization_rate": 0.75,
            "adherence_to_schedule": 0.95
        },
        "trends": {
            "handle_time_trend": "improving",
            "satisfaction_trend": "stable", 
            "resolution_trend": "improving"
        },
        "coaching_opportunities": [
            "Reduce average handle time by 30 seconds",
            "Improve first-call resolution rate to 85%"
        ]
    }

@router.post("/capacity-planning")
async def generate_capacity_plan(planning_horizon_days: int = 90):
    """Generate capacity planning recommendations"""
    # TODO: Implement capacity planning algorithm
    
    return {
        "planning_horizon_days": planning_horizon_days,
        "current_capacity": {
            "total_agents": 25,
            "peak_capacity": 50,  # max concurrent interactions
            "utilization_rate": 0.78
        },
        "projected_needs": {
            "additional_agents_needed": 3,
            "peak_periods": ["Monday 9-11 AM", "Friday 2-4 PM"],
            "skill_gaps": ["technical_support", "billing_specialist"]
        },
        "recommendations": [
            {
                "action": "hire_agents",
                "count": 3,
                "skills_required": ["general", "technical"],
                "timeline": "within_30_days",
                "cost_impact": 15000  # monthly cost increase
            },
            {
                "action": "cross_train",
                "agent_count": 5,
                "skills_to_add": ["billing"],
                "timeline": "within_14_days",
                "efficiency_gain": 0.15
            }
        ]
    }