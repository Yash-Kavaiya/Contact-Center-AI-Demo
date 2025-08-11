from sqlalchemy import Column, String, Float, Integer, DateTime, Boolean, Text, JSON, ForeignKey, Index
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime
import re
from typing import Optional, List

# PII Detection Patterns
PII_PATTERNS = {
    'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
    'phone': r'(\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',
    'ssn': r'\b\d{3}-?\d{2}-?\d{4}\b',
    'credit_card': r'\b(?:\d{4}[-\s]?){3}\d{4}\b',
    'ip_address': r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b',
    'address': r'\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Court|Ct|Place|Pl)',
}

def detect_pii(text: str) -> List[str]:
    """Detect PII in text and return list of detected types"""
    detected_pii = []
    for pii_type, pattern in PII_PATTERNS.items():
        if re.search(pattern, text, re.IGNORECASE):
            detected_pii.append(pii_type)
    return detected_pii

def redact_pii(text: str) -> str:
    """Redact PII from text"""
    redacted_text = text
    for pii_type, pattern in PII_PATTERNS.items():
        redacted_text = re.sub(pattern, f'[REDACTED_{pii_type.upper()}]', redacted_text, flags=re.IGNORECASE)
    return redacted_text

# SQLAlchemy ORM Models

class CustomerORM(Base):
    __tablename__ = "customers"
    
    id = Column(String, primary_key=True, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, index=True)
    phone = Column(String, index=True)
    preferred_language = Column(String, default="en")
    timezone = Column(String, default="UTC")
    lifetime_value = Column(Float, default=0.0)
    churn_risk_score = Column(Float, default=0.0)
    compliance_flags = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Emotional profile fields
    current_emotional_state = Column(String, default="calm")
    patience_level = Column(Float, default=0.5)
    communication_style = Column(String, default="neutral")
    
    # Preferences
    preferred_channels = Column(JSON, default=list)
    contact_time_preferences = Column(JSON, default=dict)
    accessibility_needs = Column(JSON, default=list)
    
    # Relationships
    interactions = relationship("InteractionORM", back_populates="customer")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_customer_email_phone', 'email', 'phone'),
        Index('idx_customer_created', 'created_at'),
        Index('idx_customer_churn_risk', 'churn_risk_score'),
    )

class InteractionORM(Base):
    __tablename__ = "interactions"
    
    id = Column(String, primary_key=True, index=True)
    customer_id = Column(String, ForeignKey("customers.id"), nullable=False, index=True)
    agent_id = Column(String, ForeignKey("agents.id"), index=True)
    channel = Column(String, nullable=False, index=True)
    status = Column(String, default="active", index=True)
    start_time = Column(DateTime, default=datetime.utcnow, index=True)
    end_time = Column(DateTime, index=True)
    priority = Column(Integer, default=3, index=True)
    
    # Sentiment and quality
    overall_sentiment = Column(Float)
    emotional_state = Column(String)
    sentiment_confidence = Column(Float)
    escalation_risk = Column(Float, default=0.0)
    
    # Resolution
    is_resolved = Column(Boolean, default=False)
    resolution_type = Column(String)
    resolution_notes = Column(Text)
    customer_satisfaction = Column(Float)
    follow_up_required = Column(Boolean, default=False)
    
    # Quality scores
    overall_quality_score = Column(Float)
    compliance_score = Column(Float)
    customer_satisfaction_score = Column(Float)
    resolution_effectiveness = Column(Float)
    communication_quality = Column(Float)
    quality_scored_at = Column(DateTime)
    
    # Metadata
    tags = Column(JSON, default=list)
    transcript_summary = Column(Text)
    ai_assistance_count = Column(Integer, default=0)
    
    # Relationships
    customer = relationship("CustomerORM", back_populates="interactions")
    agent = relationship("AgentORM", back_populates="interactions")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_interaction_customer_time', 'customer_id', 'start_time'),
        Index('idx_interaction_agent_time', 'agent_id', 'start_time'),
        Index('idx_interaction_channel_status', 'channel', 'status'),
        Index('idx_interaction_priority_time', 'priority', 'start_time'),
    )

class AgentORM(Base):
    __tablename__ = "agents"
    
    id = Column(String, primary_key=True, index=True)
    employee_id = Column(String, unique=True, nullable=False, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    department = Column(String, nullable=False, index=True)
    hire_date = Column(DateTime, nullable=False)
    supervisor_id = Column(String, ForeignKey("agents.id"))
    
    # Status and capacity
    current_status = Column(String, default="offline", index=True)
    max_concurrent_interactions = Column(Integer, default=1)
    current_interactions = Column(Integer, default=0)
    
    # Skills and compatibility
    technical_skills = Column(JSON, default=list)
    language_skills = Column(JSON, default=list)
    soft_skills = Column(JSON, default=list)
    certifications = Column(JSON, default=list)
    skill_levels = Column(JSON, default=dict)
    
    # Emotional compatibility
    patience_level = Column(Float, default=0.5)
    empathy_score = Column(Float, default=0.5)
    agent_communication_style = Column(String, default="neutral")
    stress_tolerance = Column(Float, default=0.5)
    preferred_customer_types = Column(JSON, default=list)
    
    # Performance metrics
    average_handle_time = Column(Float, default=0.0)
    first_call_resolution_rate = Column(Float, default=0.0)
    customer_satisfaction_avg = Column(Float, default=3.0)
    quality_score_avg = Column(Float, default=0.0)
    interactions_handled = Column(Integer, default=0)
    escalation_rate = Column(Float, default=0.0)
    performance_last_updated = Column(DateTime, default=datetime.utcnow)
    
    # Workload and preferences
    preferred_channels = Column(JSON, default=list)
    availability_schedule = Column(JSON, default=dict)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    interactions = relationship("InteractionORM", back_populates="agent")
    supervised_agents = relationship("AgentORM", remote_side=[id])
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_agent_status_department', 'current_status', 'department'),
        Index('idx_agent_performance', 'quality_score_avg', 'customer_satisfaction_avg'),
        Index('idx_agent_capacity', 'current_interactions', 'max_concurrent_interactions'),
    )

class TranscriptSegmentORM(Base):
    __tablename__ = "transcript_segments"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    interaction_id = Column(String, ForeignKey("interactions.id"), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    speaker = Column(String, nullable=False)  # "customer" or "agent"
    text = Column(Text, nullable=False)
    confidence = Column(Float, default=1.0)
    sentiment_score = Column(Float)
    
    # PII detection
    contains_pii = Column(Boolean, default=False)
    pii_types = Column(JSON, default=list)
    redacted_text = Column(Text)
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_transcript_interaction_time', 'interaction_id', 'timestamp'),
        Index('idx_transcript_speaker', 'speaker'),
        Index('idx_transcript_pii', 'contains_pii'),
    )
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if self.text:
            # Detect and redact PII
            detected_pii = detect_pii(self.text)
            self.contains_pii = len(detected_pii) > 0
            self.pii_types = detected_pii
            self.redacted_text = redact_pii(self.text) if self.contains_pii else self.text

class AIAssistanceLogORM(Base):
    __tablename__ = "ai_assistance_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    interaction_id = Column(String, ForeignKey("interactions.id"), nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    assistance_type = Column(String, nullable=False, index=True)  # "suggestion", "knowledge_base", "next_best_action"
    content = Column(Text, nullable=False)
    was_used = Column(Boolean, default=False)
    effectiveness_rating = Column(Float)
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_ai_assistance_interaction', 'interaction_id', 'timestamp'),
        Index('idx_ai_assistance_type_used', 'assistance_type', 'was_used'),
    )

class CustomerContextORM(Base):
    __tablename__ = "customer_contexts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(String, ForeignKey("customers.id"), nullable=False, unique=True, index=True)
    context_summary = Column(Text)
    predicted_needs = Column(JSON, default=list)
    last_interaction = Column(DateTime, index=True)
    context_version = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_context_customer_updated', 'customer_id', 'updated_at'),
    )

# Validation functions for Pydantic models
def validate_customer_data(customer_data: dict) -> dict:
    """Validate customer data and detect PII"""
    validation_result = {
        'is_valid': True,
        'pii_detected': [],
        'errors': []
    }
    
    # Check for PII in text fields
    text_fields = ['first_name', 'last_name', 'email', 'phone']
    for field in text_fields:
        if field in customer_data and customer_data[field]:
            pii_types = detect_pii(str(customer_data[field]))
            if pii_types:
                validation_result['pii_detected'].extend(pii_types)
    
    # Validate email format
    if 'email' in customer_data and customer_data['email']:
        email_pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$'
        if not re.match(email_pattern, customer_data['email']):
            validation_result['errors'].append('Invalid email format')
            validation_result['is_valid'] = False
    
    # Validate phone format
    if 'phone' in customer_data and customer_data['phone']:
        phone_pattern = r'^\+?1?[-.\s]?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})$'
        if not re.match(phone_pattern, customer_data['phone']):
            validation_result['errors'].append('Invalid phone format')
            validation_result['is_valid'] = False
    
    return validation_result

def validate_interaction_data(interaction_data: dict) -> dict:
    """Validate interaction data and detect PII in transcript"""
    validation_result = {
        'is_valid': True,
        'pii_detected': [],
        'errors': []
    }
    
    # Check transcript for PII
    if 'transcript' in interaction_data:
        for segment in interaction_data['transcript']:
            if 'text' in segment and segment['text']:
                pii_types = detect_pii(segment['text'])
                if pii_types:
                    validation_result['pii_detected'].extend(pii_types)
    
    # Validate sentiment scores
    if 'sentiment' in interaction_data and interaction_data['sentiment']:
        sentiment = interaction_data['sentiment']
        if 'overall_sentiment' in sentiment:
            score = sentiment['overall_sentiment']
            if not isinstance(score, (int, float)) or score < -1 or score > 1:
                validation_result['errors'].append('Sentiment score must be between -1 and 1')
                validation_result['is_valid'] = False
    
    return validation_result

def validate_agent_data(agent_data: dict) -> dict:
    """Validate agent data"""
    validation_result = {
        'is_valid': True,
        'pii_detected': [],
        'errors': []
    }
    
    # Validate email format
    if 'email' in agent_data and agent_data['email']:
        email_pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$'
        if not re.match(email_pattern, agent_data['email']):
            validation_result['errors'].append('Invalid email format')
            validation_result['is_valid'] = False
    
    # Validate employee ID format
    if 'employee_id' in agent_data and agent_data['employee_id']:
        if len(agent_data['employee_id']) < 3:
            validation_result['errors'].append('Employee ID must be at least 3 characters')
            validation_result['is_valid'] = False
    
    # Validate performance metrics ranges
    performance_fields = {
        'patience_level': (0.0, 1.0),
        'empathy_score': (0.0, 1.0),
        'stress_tolerance': (0.0, 1.0),
        'first_call_resolution_rate': (0.0, 1.0),
        'escalation_rate': (0.0, 1.0),
        'customer_satisfaction_avg': (1.0, 5.0),
        'quality_score_avg': (0.0, 100.0)
    }
    
    for field, (min_val, max_val) in performance_fields.items():
        if field in agent_data and agent_data[field] is not None:
            value = agent_data[field]
            if not isinstance(value, (int, float)) or value < min_val or value > max_val:
                validation_result['errors'].append(f'{field} must be between {min_val} and {max_val}')
                validation_result['is_valid'] = False
    
    return validation_result