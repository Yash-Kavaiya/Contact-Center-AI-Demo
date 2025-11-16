from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from models import QualityScore, Interaction
from orm_models import InteractionORM
from database import get_db
from services.quality_service import get_quality_engine, CoachingRecommendation as QualityCoachingRec
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

router = APIRouter()

class QualityAssessment(BaseModel):
    interaction_id: str
    quality_score: QualityScore
    assessment_notes: str
    compliance_violations: List[str] = []
    coaching_recommendations: List[str] = []
    auto_generated: bool = True

class CoachingRecommendation(BaseModel):
    agent_id: str
    recommendation_type: str
    priority: int  # 1-5, 1 being highest
    description: str
    suggested_actions: List[str]
    expected_improvement: str
    created_at: datetime = datetime.utcnow()

class ComplianceAlert(BaseModel):
    alert_id: str
    interaction_id: str
    agent_id: str
    violation_type: str
    severity: str  # low, medium, high, critical
    description: str
    remediation_steps: List[str]
    created_at: datetime = datetime.utcnow()

@router.post("/assess/{interaction_id}", response_model=QualityAssessment)
async def assess_interaction_quality(interaction_id: str, db: Session = Depends(get_db)):
    """Automatically assess interaction quality using AI"""
    # Get interaction from database
    interaction = db.query(InteractionORM).filter(InteractionORM.id == interaction_id).first()

    if not interaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Interaction {interaction_id} not found"
        )

    # Prepare transcript data
    transcript_data = []
    if hasattr(interaction, 'transcript_segments') and interaction.transcript_segments:
        transcript_data = [
            {
                "speaker": seg.get("speaker", "unknown"),
                "text": seg.get("text", ""),
                "timestamp": seg.get("timestamp")
            }
            for seg in interaction.transcript_segments
        ]

    # Calculate duration
    duration_seconds = 0
    if interaction.end_time and interaction.start_time:
        duration_seconds = int((interaction.end_time - interaction.start_time).total_seconds())

    # Get sentiment data if available
    sentiment_data = None
    if interaction.overall_sentiment is not None:
        sentiment_data = {
            "overall_sentiment": interaction.overall_sentiment,
            "emotional_state": interaction.emotional_state
        }

    # Score the interaction using quality engine
    quality_engine = get_quality_engine()
    quality_result = quality_engine.score_interaction(
        interaction_id=interaction_id,
        transcript=transcript_data,
        duration_seconds=duration_seconds or 300,
        customer_satisfaction=interaction.customer_satisfaction,
        is_resolved=interaction.is_resolved or False,
        sentiment_data=sentiment_data
    )

    # Convert to Pydantic model
    pydantic_quality_score = QualityScore(
        overall_score=quality_result.overall_score,
        compliance_score=quality_result.compliance_score,
        customer_satisfaction_score=quality_result.customer_satisfaction_score,
        resolution_effectiveness=quality_result.resolution_effectiveness,
        communication_quality=quality_result.communication_quality,
        scored_at=quality_result.scored_at
    )

    # Check compliance
    is_compliant, violations = quality_engine.check_compliance(
        transcript_data,
        {"contains_pii": False, "was_escalated": False}
    )

    compliance_violations = [
        f"{v.violation_type}: {v.description}" for v in violations
    ]

    assessment = QualityAssessment(
        interaction_id=interaction_id,
        quality_score=pydantic_quality_score,
        assessment_notes=f"Automated quality assessment. Overall score: {quality_result.overall_score:.1f}/100",
        compliance_violations=compliance_violations,
        coaching_recommendations=quality_result.coaching_recommendations
    )

    return assessment

@router.get("/scores/{agent_id}")
async def get_agent_quality_scores(agent_id: str, days: int = 30):
    """Get quality scores for specific agent over time period"""
    # TODO: Implement actual score retrieval from storage
    
    mock_scores = [
        {
            "date": "2024-01-15",
            "overall_score": 85.5,
            "interactions_scored": 12,
            "compliance_score": 92.0,
            "customer_satisfaction": 88.0
        },
        {
            "date": "2024-01-14",
            "overall_score": 82.3,
            "interactions_scored": 15,
            "compliance_score": 89.5,
            "customer_satisfaction": 85.0
        }
    ]
    
    return {
        "agent_id": agent_id,
        "period_days": days,
        "average_score": 83.9,
        "trend": "improving",
        "daily_scores": mock_scores
    }

@router.get("/coaching-recommendations/{agent_id}", response_model=List[CoachingRecommendation])
async def get_coaching_recommendations(agent_id: str):
    """Get AI-generated coaching recommendations for agent"""
    mock_recommendations = [
        CoachingRecommendation(
            agent_id=agent_id,
            recommendation_type="communication",
            priority=2,
            description="Improve active listening skills during customer interactions",
            suggested_actions=[
                "Practice paraphrasing customer concerns",
                "Use more empathetic language",
                "Allow customers to finish speaking before responding"
            ],
            expected_improvement="15% increase in customer satisfaction scores"
        ),
        CoachingRecommendation(
            agent_id=agent_id,
            recommendation_type="technical",
            priority=3,
            description="Enhance knowledge of product features",
            suggested_actions=[
                "Complete advanced product training module",
                "Shadow senior agents on complex cases",
                "Review knowledge base articles daily"
            ],
            expected_improvement="Reduced escalation rate and faster resolution times"
        )
    ]
    
    return mock_recommendations

@router.get("/compliance-alerts", response_model=List[ComplianceAlert])
async def get_compliance_alerts(severity: Optional[str] = None, limit: int = 50):
    """Get recent compliance alerts with optional severity filter"""
    mock_alerts = [
        ComplianceAlert(
            alert_id="alert_001",
            interaction_id="int_123",
            agent_id="agent_456",
            violation_type="PII_EXPOSURE",
            severity="high",
            description="Agent shared customer SSN without proper verification",
            remediation_steps=[
                "Immediate coaching on PII handling procedures",
                "Review interaction recording with supervisor",
                "Complete compliance refresher training"
            ]
        ),
        ComplianceAlert(
            alert_id="alert_002",
            interaction_id="int_124",
            agent_id="agent_789",
            violation_type="GDPR_CONSENT",
            severity="medium",
            description="Customer data processed without explicit consent verification",
            remediation_steps=[
                "Verify customer consent retroactively",
                "Update interaction notes with consent status",
                "Review GDPR procedures with agent"
            ]
        )
    ]
    
    if severity:
        mock_alerts = [alert for alert in mock_alerts if alert.severity == severity]
    
    return mock_alerts[:limit]

@router.post("/compliance-check/{interaction_id}")
async def run_compliance_check(interaction_id: str):
    """Run automated compliance check on interaction"""
    # TODO: Implement actual compliance checking logic
    
    compliance_results = {
        "interaction_id": interaction_id,
        "compliance_status": "passed",
        "checks_performed": [
            "PII_detection",
            "GDPR_compliance",
            "PCI_DSS_compliance",
            "call_recording_consent"
        ],
        "violations_found": [],
        "risk_score": 0.15,  # 0-1 scale
        "recommendations": [
            "Continue following current procedures",
            "Document customer consent clearly"
        ]
    }
    
    return compliance_results

@router.get("/performance-trends/{agent_id}")
async def get_performance_trends(agent_id: str, metric: str = "overall_score", days: int = 30):
    """Get performance trend analysis for specific agent and metric"""
    # TODO: Implement actual trend analysis
    
    trend_data = {
        "agent_id": agent_id,
        "metric": metric,
        "period_days": days,
        "trend_direction": "improving",
        "trend_strength": 0.65,  # 0-1 scale
        "current_value": 85.5,
        "period_start_value": 78.2,
        "improvement_percentage": 9.3,
        "data_points": [
            {"date": "2024-01-01", "value": 78.2},
            {"date": "2024-01-08", "value": 80.1},
            {"date": "2024-01-15", "value": 85.5}
        ]
    }
    
    return trend_data