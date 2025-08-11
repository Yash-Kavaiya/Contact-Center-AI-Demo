from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

# Enums for various status and type fields
class InteractionChannel(str, Enum):
    VOICE = "voice"
    EMAIL = "email"
    CHAT = "chat"
    SMS = "sms"
    SOCIAL = "social"
    VIDEO = "video"
    COBROWSE = "cobrowse"

class AgentStatus(str, Enum):
    AVAILABLE = "available"
    BUSY = "busy"
    AWAY = "away"
    OFFLINE = "offline"
    BREAK = "break"

class InteractionStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    TRANSFERRED = "transferred"
    ABANDONED = "abandoned"

class EmotionalState(str, Enum):
    CALM = "calm"
    FRUSTRATED = "frustrated"
    ANGRY = "angry"
    SATISFIED = "satisfied"
    CONFUSED = "confused"
    EXCITED = "excited"

# Customer Models
class CustomerProfile(BaseModel):
    first_name: str
    last_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    preferred_language: str = "en"
    timezone: str = "UTC"
    created_at: datetime = Field(default_factory=datetime.utcnow)

class EmotionalProfile(BaseModel):
    current_state: EmotionalState = EmotionalState.CALM
    historical_states: List[Dict[str, Any]] = Field(default_factory=list)
    patience_level: float = Field(ge=0.0, le=1.0, default=0.5)
    communication_style: str = "neutral"
    trigger_words: List[str] = Field(default_factory=list)

class CustomerPreferences(BaseModel):
    preferred_channels: List[InteractionChannel] = Field(default_factory=list)
    preferred_agents: List[str] = Field(default_factory=list)
    contact_time_preferences: Dict[str, Any] = Field(default_factory=dict)
    language_preference: str = "en"
    accessibility_needs: List[str] = Field(default_factory=list)

class ChurnRiskScore(BaseModel):
    score: float = Field(ge=0.0, le=1.0)
    factors: List[str] = Field(default_factory=list)
    last_calculated: datetime = Field(default_factory=datetime.utcnow)
    trend: str = "stable"  # increasing, decreasing, stable

class Customer(BaseModel):
    id: str
    profile: CustomerProfile
    interaction_history_summary: List[Dict[str, Any]] = Field(default_factory=list)
    preferences: CustomerPreferences = Field(default_factory=CustomerPreferences)
    emotional_profile: EmotionalProfile = Field(default_factory=EmotionalProfile)
    lifetime_value: float = 0.0
    churn_risk: ChurnRiskScore = Field(default_factory=lambda: ChurnRiskScore(score=0.0))
    compliance_flags: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Interaction Models
class TranscriptSegment(BaseModel):
    timestamp: datetime
    speaker: str  # "customer" or "agent"
    text: str
    confidence: float = Field(ge=0.0, le=1.0, default=1.0)
    sentiment_score: Optional[float] = Field(ge=-1.0, le=1.0, default=None)

class SentimentAnalysis(BaseModel):
    overall_sentiment: float = Field(ge=-1.0, le=1.0)
    emotional_state: EmotionalState
    confidence: float = Field(ge=0.0, le=1.0)
    key_phrases: List[str] = Field(default_factory=list)
    escalation_risk: float = Field(ge=0.0, le=1.0, default=0.0)

class ResolutionStatus(BaseModel):
    is_resolved: bool = False
    resolution_type: Optional[str] = None
    resolution_notes: Optional[str] = None
    customer_satisfaction: Optional[float] = Field(ge=1.0, le=5.0, default=None)
    follow_up_required: bool = False

class QualityScore(BaseModel):
    overall_score: float = Field(ge=0.0, le=100.0)
    compliance_score: float = Field(ge=0.0, le=100.0)
    customer_satisfaction_score: float = Field(ge=0.0, le=100.0)
    resolution_effectiveness: float = Field(ge=0.0, le=100.0)
    communication_quality: float = Field(ge=0.0, le=100.0)
    scored_at: datetime = Field(default_factory=datetime.utcnow)

class AIAssistanceLog(BaseModel):
    timestamp: datetime
    assistance_type: str  # "suggestion", "knowledge_base", "next_best_action"
    content: str
    was_used: bool = False
    effectiveness_rating: Optional[float] = Field(ge=0.0, le=1.0, default=None)

class Interaction(BaseModel):
    id: str
    customer_id: str
    agent_id: Optional[str] = None
    channel: InteractionChannel
    status: InteractionStatus = InteractionStatus.ACTIVE
    start_time: datetime = Field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    transcript: List[TranscriptSegment] = Field(default_factory=list)
    sentiment: Optional[SentimentAnalysis] = None
    resolution: ResolutionStatus = Field(default_factory=ResolutionStatus)
    quality_score: Optional[QualityScore] = None
    ai_assistance_used: List[AIAssistanceLog] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)
    priority: int = Field(ge=1, le=5, default=3)

# Agent Models
class SkillSet(BaseModel):
    technical_skills: List[str] = Field(default_factory=list)
    language_skills: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    skill_levels: Dict[str, float] = Field(default_factory=dict)  # skill -> proficiency (0-1)

class EmotionalCompatibilityProfile(BaseModel):
    patience_level: float = Field(ge=0.0, le=1.0, default=0.5)
    empathy_score: float = Field(ge=0.0, le=1.0, default=0.5)
    communication_style: str = "neutral"
    preferred_customer_types: List[str] = Field(default_factory=list)
    stress_tolerance: float = Field(ge=0.0, le=1.0, default=0.5)

class PerformanceMetrics(BaseModel):
    average_handle_time: float = 0.0  # in seconds
    first_call_resolution_rate: float = Field(ge=0.0, le=1.0, default=0.0)
    customer_satisfaction_avg: float = Field(ge=1.0, le=5.0, default=3.0)
    quality_score_avg: float = Field(ge=0.0, le=100.0, default=0.0)
    interactions_handled: int = 0
    escalation_rate: float = Field(ge=0.0, le=1.0, default=0.0)
    last_updated: datetime = Field(default_factory=datetime.utcnow)

class WorkloadCapacity(BaseModel):
    max_concurrent_interactions: int = Field(ge=1, default=1)
    current_interactions: int = Field(ge=0, default=0)
    preferred_channels: List[InteractionChannel] = Field(default_factory=list)
    availability_schedule: Dict[str, Any] = Field(default_factory=dict)

class AgentProfile(BaseModel):
    first_name: str
    last_name: str
    employee_id: str
    email: str
    department: str
    hire_date: datetime
    supervisor_id: Optional[str] = None

class Agent(BaseModel):
    id: str
    profile: AgentProfile
    skills: SkillSet = Field(default_factory=SkillSet)
    emotional_compatibility: EmotionalCompatibilityProfile = Field(default_factory=EmotionalCompatibilityProfile)
    performance_metrics: PerformanceMetrics = Field(default_factory=PerformanceMetrics)
    current_status: AgentStatus = AgentStatus.OFFLINE
    workload_capacity: WorkloadCapacity = Field(default_factory=WorkloadCapacity)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Context and AI Models
class CustomerContext(BaseModel):
    customer_id: str
    interaction_history: List[Dict[str, Any]] = Field(default_factory=list)
    preferences: CustomerPreferences = Field(default_factory=CustomerPreferences)
    emotional_profile: EmotionalProfile = Field(default_factory=EmotionalProfile)
    predicted_needs: List[Dict[str, Any]] = Field(default_factory=list)
    lifetime_value: float = 0.0
    churn_risk: float = Field(ge=0.0, le=1.0, default=0.0)
    last_interaction: Optional[datetime] = None
    context_summary: str = ""

class NextBestAction(BaseModel):
    action_type: str
    description: str
    confidence: float = Field(ge=0.0, le=1.0)
    expected_outcome: str
    priority: int = Field(ge=1, le=5, default=3)
    estimated_impact: float = Field(ge=0.0, le=1.0, default=0.5)

class AIRecommendation(BaseModel):
    recommendation_id: str
    customer_id: str
    agent_id: Optional[str] = None
    recommendation_type: str
    content: str
    confidence: float = Field(ge=0.0, le=1.0)
    next_best_actions: List[NextBestAction] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None