from fastapi import APIRouter, HTTPException, status, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from models import CustomerContext, AIRecommendation, NextBestAction, Customer, CustomerProfile, EmotionalProfile, CustomerPreferences
from orm_models import CustomerORM, CustomerContextORM, InteractionORM
from storage import json_storage, memory_cache
from database import get_db
from context_memory import context_memory_manager, conversation_history_manager
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import json

router = APIRouter()

@router.get("/customer/{customer_id}", response_model=CustomerContext)
async def get_customer_context(customer_id: str, db: Session = Depends(get_db)):
    """Retrieve complete customer context for AI processing"""
    # Try to get from advanced memory manager first
    cached_context_data = await context_memory_manager.get_context(customer_id)
    if cached_context_data:
        return CustomerContext(**cached_context_data)
    
    # Query SQLite database for customer data
    customer = db.query(CustomerORM).filter(CustomerORM.id == customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    
    # Get customer context from database
    context_orm = db.query(CustomerContextORM).filter(CustomerContextORM.customer_id == customer_id).first()
    
    # Get recent interaction history (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    recent_interactions = db.query(InteractionORM).filter(
        InteractionORM.customer_id == customer_id,
        InteractionORM.start_time >= thirty_days_ago
    ).order_by(InteractionORM.start_time.desc()).limit(10).all()
    
    # Build interaction history summary
    interaction_history = []
    for interaction in recent_interactions:
        interaction_summary = {
            "interaction_id": interaction.id,
            "channel": interaction.channel,
            "start_time": interaction.start_time.isoformat(),
            "end_time": interaction.end_time.isoformat() if interaction.end_time else None,
            "status": interaction.status,
            "sentiment": interaction.overall_sentiment,
            "emotional_state": interaction.emotional_state,
            "is_resolved": interaction.is_resolved,
            "customer_satisfaction": interaction.customer_satisfaction,
            "tags": interaction.tags or []
        }
        interaction_history.append(interaction_summary)
    
    # Get recent conversation history
    recent_conversation = await conversation_history_manager.get_recent_conversation(customer_id)
    
    # Build comprehensive customer context
    context = CustomerContext(
        customer_id=customer_id,
        interaction_history=interaction_history,
        preferences=CustomerPreferences(
            preferred_channels=customer.preferred_channels or [],
            contact_time_preferences=customer.contact_time_preferences or {},
            language_preference=customer.preferred_language,
            accessibility_needs=customer.accessibility_needs or []
        ),
        emotional_profile=EmotionalProfile(
            current_state=customer.current_emotional_state,
            patience_level=customer.patience_level,
            communication_style=customer.communication_style
        ),
        predicted_needs=context_orm.predicted_needs if context_orm else [],
        lifetime_value=customer.lifetime_value,
        churn_risk=customer.churn_risk_score,
        last_interaction=recent_interactions[0].start_time if recent_interactions else None,
        context_summary=context_orm.context_summary if context_orm else ""
    )
    
    # Store in advanced memory manager
    await context_memory_manager.set_context(customer_id, context.model_dump(), is_dirty=False)
    
    return context

@router.post("/customer/{customer_id}")
async def update_customer_context(
    customer_id: str, 
    context: CustomerContext, 
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Update customer context with new interaction data"""
    try:
        # Update SQLite database
        customer = db.query(CustomerORM).filter(CustomerORM.id == customer_id).first()
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Update customer emotional profile and preferences
        customer.current_emotional_state = context.emotional_profile.current_state
        customer.patience_level = context.emotional_profile.patience_level
        customer.communication_style = context.emotional_profile.communication_style
        customer.preferred_channels = context.preferences.preferred_channels
        customer.contact_time_preferences = context.preferences.contact_time_preferences
        customer.accessibility_needs = context.preferences.accessibility_needs
        customer.lifetime_value = context.lifetime_value
        customer.churn_risk_score = context.churn_risk
        customer.updated_at = datetime.utcnow()
        
        # Update or create customer context record
        context_orm = db.query(CustomerContextORM).filter(CustomerContextORM.customer_id == customer_id).first()
        if context_orm:
            context_orm.context_summary = context.context_summary
            context_orm.predicted_needs = context.predicted_needs
            context_orm.last_interaction = context.last_interaction
            context_orm.context_version += 1
            context_orm.updated_at = datetime.utcnow()
        else:
            context_orm = CustomerContextORM(
                customer_id=customer_id,
                context_summary=context.context_summary,
                predicted_needs=context.predicted_needs,
                last_interaction=context.last_interaction,
                context_version=1
            )
            db.add(context_orm)
        
        db.commit()
        
        # Update advanced memory manager
        await context_memory_manager.set_context(customer_id, context.model_dump(), is_dirty=True)
        
        # Schedule background sync to persistent storage
        background_tasks.add_task(context_memory_manager.sync_context_to_storage, customer_id)
        
        return {
            "message": "Customer context updated successfully",
            "context_version": context_orm.context_version,
            "updated_at": context_orm.updated_at.isoformat()
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update customer context: {str(e)}"
        )

@router.put("/customer/{customer_id}")
async def create_or_update_customer_context(customer_id: str, context: CustomerContext, db: Session = Depends(get_db)):
    """Create or update customer context (upsert operation)"""
    return await update_customer_context(customer_id, context, db)

@router.delete("/customer/{customer_id}")
async def delete_customer_context(customer_id: str, db: Session = Depends(get_db)):
    """Delete customer context data"""
    try:
        # Remove from database
        context_orm = db.query(CustomerContextORM).filter(CustomerContextORM.customer_id == customer_id).first()
        if context_orm:
            db.delete(context_orm)
            db.commit()
        
        # Remove from JSON storage
        await json_storage.delete_json("context", customer_id)
        
        # Remove from memory cache
        memory_cache.delete(f"context_{customer_id}")
        
        return {"message": "Customer context deleted successfully"}
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete customer context: {str(e)}"
        )

@router.get("/customer/{customer_id}/history")
async def get_customer_interaction_history(
    customer_id: str, 
    limit: int = 20, 
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Get detailed customer interaction history"""
    try:
        # Calculate date range
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Query interactions with details
        interactions = db.query(InteractionORM).filter(
            InteractionORM.customer_id == customer_id,
            InteractionORM.start_time >= start_date
        ).order_by(InteractionORM.start_time.desc()).limit(limit).all()
        
        interaction_details = []
        for interaction in interactions:
            detail = {
                "interaction_id": interaction.id,
                "channel": interaction.channel,
                "status": interaction.status,
                "start_time": interaction.start_time.isoformat(),
                "end_time": interaction.end_time.isoformat() if interaction.end_time else None,
                "duration_minutes": (
                    (interaction.end_time - interaction.start_time).total_seconds() / 60
                    if interaction.end_time else None
                ),
                "agent_id": interaction.agent_id,
                "priority": interaction.priority,
                "sentiment": {
                    "overall_sentiment": interaction.overall_sentiment,
                    "emotional_state": interaction.emotional_state,
                    "confidence": interaction.sentiment_confidence,
                    "escalation_risk": interaction.escalation_risk
                },
                "resolution": {
                    "is_resolved": interaction.is_resolved,
                    "resolution_type": interaction.resolution_type,
                    "customer_satisfaction": interaction.customer_satisfaction,
                    "follow_up_required": interaction.follow_up_required
                },
                "quality_scores": {
                    "overall_score": interaction.overall_quality_score,
                    "compliance_score": interaction.compliance_score,
                    "communication_quality": interaction.communication_quality,
                    "resolution_effectiveness": interaction.resolution_effectiveness
                },
                "tags": interaction.tags or [],
                "ai_assistance_count": interaction.ai_assistance_count
            }
            interaction_details.append(detail)
        
        return {
            "customer_id": customer_id,
            "total_interactions": len(interaction_details),
            "date_range": {
                "start": start_date.isoformat(),
                "end": datetime.utcnow().isoformat()
            },
            "interactions": interaction_details
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve interaction history: {str(e)}"
        )

@router.get("/customer/{customer_id}/summary")
async def get_customer_context_summary(customer_id: str, db: Session = Depends(get_db)):
    """Get a summarized view of customer context for quick reference"""
    try:
        # Get customer basic info
        customer = db.query(CustomerORM).filter(CustomerORM.id == customer_id).first()
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Get context record
        context_orm = db.query(CustomerContextORM).filter(CustomerContextORM.customer_id == customer_id).first()
        
        # Get recent interaction stats
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        recent_interactions = db.query(InteractionORM).filter(
            InteractionORM.customer_id == customer_id,
            InteractionORM.start_time >= thirty_days_ago
        ).all()
        
        # Calculate summary statistics
        total_interactions = len(recent_interactions)
        resolved_interactions = sum(1 for i in recent_interactions if i.is_resolved)
        avg_satisfaction = (
            sum(i.customer_satisfaction for i in recent_interactions if i.customer_satisfaction) /
            len([i for i in recent_interactions if i.customer_satisfaction])
            if any(i.customer_satisfaction for i in recent_interactions) else None
        )
        
        # Channel distribution
        channel_counts = {}
        for interaction in recent_interactions:
            channel_counts[interaction.channel] = channel_counts.get(interaction.channel, 0) + 1
        
        summary = {
            "customer_id": customer_id,
            "customer_profile": {
                "name": f"{customer.first_name} {customer.last_name}",
                "email": customer.email,
                "phone": customer.phone,
                "preferred_language": customer.preferred_language,
                "timezone": customer.timezone
            },
            "context_info": {
                "context_summary": context_orm.context_summary if context_orm else "",
                "last_interaction": context_orm.last_interaction.isoformat() if context_orm and context_orm.last_interaction else None,
                "context_version": context_orm.context_version if context_orm else 0
            },
            "emotional_profile": {
                "current_state": customer.current_emotional_state,
                "patience_level": customer.patience_level,
                "communication_style": customer.communication_style
            },
            "interaction_stats": {
                "total_interactions_30d": total_interactions,
                "resolution_rate": resolved_interactions / total_interactions if total_interactions > 0 else 0,
                "average_satisfaction": avg_satisfaction,
                "channel_distribution": channel_counts
            },
            "risk_indicators": {
                "churn_risk": customer.churn_risk_score,
                "lifetime_value": customer.lifetime_value,
                "compliance_flags": customer.compliance_flags or []
            }
        }
        
        return summary
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve customer summary: {str(e)}"
        )

@router.get("/recommendations/{customer_id}", response_model=List[AIRecommendation])
async def get_ai_recommendations(customer_id: str, agent_id: Optional[str] = None):
    """Get AI-powered recommendations for customer interaction"""
    # TODO: Implement actual AI recommendation logic
    # For now, return mock recommendations
    
    mock_recommendations = [
        AIRecommendation(
            recommendation_id="rec_001",
            customer_id=customer_id,
            agent_id=agent_id,
            recommendation_type="next_best_action",
            content="Offer premium support upgrade based on interaction history",
            confidence=0.85,
            next_best_actions=[
                NextBestAction(
                    action_type="upsell",
                    description="Present premium support package",
                    confidence=0.85,
                    expected_outcome="Increased customer lifetime value",
                    priority=2,
                    estimated_impact=0.7
                )
            ]
        )
    ]
    
    return mock_recommendations

@router.post("/predict-next-action/{customer_id}", response_model=List[NextBestAction])
async def predict_next_best_action(customer_id: str, interaction_context: dict):
    """Generate next-best-action predictions based on customer context"""
    # TODO: Implement ML-based prediction logic
    
    mock_actions = [
        NextBestAction(
            action_type="knowledge_base",
            description="Suggest relevant knowledge base article",
            confidence=0.92,
            expected_outcome="Faster issue resolution",
            priority=1,
            estimated_impact=0.8
        ),
        NextBestAction(
            action_type="escalation",
            description="Consider escalation to technical specialist",
            confidence=0.65,
            expected_outcome="Expert resolution",
            priority=3,
            estimated_impact=0.6
        )
    ]
    
    return mock_actions

@router.post("/customer/{customer_id}/conversation")
async def add_conversation_turn(customer_id: str, turn_data: Dict[str, Any]):
    """Add a conversation turn to the customer's conversation history"""
    await conversation_history_manager.add_conversation_turn(customer_id, turn_data)
    return {"message": "Conversation turn added successfully"}

@router.get("/customer/{customer_id}/conversation")
async def get_recent_conversation(customer_id: str, limit: int = 10):
    """Get recent conversation history for a customer"""
    conversation = await conversation_history_manager.get_recent_conversation(customer_id, limit)
    return {
        "customer_id": customer_id,
        "conversation_turns": conversation,
        "total_turns": len(conversation)
    }

@router.post("/customer/{customer_id}/conversation/flush")
async def flush_conversation_to_context(customer_id: str):
    """Flush conversation buffer to customer context"""
    await conversation_history_manager.flush_conversation_to_context(customer_id)
    return {"message": "Conversation history flushed to context successfully"}

@router.get("/memory/stats")
async def get_memory_stats():
    """Get memory management statistics"""
    stats = context_memory_manager.get_cache_stats()
    return {
        "memory_stats": stats,
        "timestamp": datetime.utcnow().isoformat()
    }

@router.post("/memory/preload")
async def preload_contexts(customer_ids: List[str]):
    """Preload contexts for a list of customers"""
    await context_memory_manager.preload_contexts(customer_ids)
    return {
        "message": f"Preloaded contexts for {len(customer_ids)} customers",
        "customer_count": len(customer_ids)
    }

@router.post("/memory/sync")
async def sync_all_contexts():
    """Manually trigger synchronization of all dirty contexts"""
    await context_memory_manager.sync_all_dirty_contexts()
    return {"message": "Context synchronization completed"}

@router.delete("/memory/customer/{customer_id}")
async def invalidate_customer_cache(customer_id: str):
    """Invalidate customer context cache"""
    await context_memory_manager.invalidate_context(customer_id)
    return {"message": f"Cache invalidated for customer {customer_id}"}