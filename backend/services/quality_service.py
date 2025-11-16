"""
Quality Management Service
Automated quality scoring, compliance monitoring, and coaching recommendations
"""

import os
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import logging
import re

logger = logging.getLogger(__name__)


@dataclass
class QualityScore:
    """Quality assessment result"""
    interaction_id: str
    overall_score: float  # 0-100
    compliance_score: float  # 0-100
    customer_satisfaction_score: float  # 0-100
    resolution_effectiveness: float  # 0-100
    communication_quality: float  # 0-100
    areas_for_improvement: List[str]
    coaching_recommendations: List[str]
    scored_at: datetime = None

    def __post_init__(self):
        if self.scored_at is None:
            self.scored_at = datetime.utcnow()

    def to_dict(self) -> Dict:
        return {
            "interaction_id": self.interaction_id,
            "overall_score": self.overall_score,
            "compliance_score": self.compliance_score,
            "customer_satisfaction_score": self.customer_satisfaction_score,
            "resolution_effectiveness": self.resolution_effectiveness,
            "communication_quality": self.communication_quality,
            "areas_for_improvement": self.areas_for_improvement,
            "coaching_recommendations": self.coaching_recommendations,
            "scored_at": self.scored_at.isoformat()
        }


@dataclass
class ComplianceViolation:
    """Compliance violation result"""
    violation_type: str
    severity: str  # low, medium, high, critical
    description: str
    timestamp: datetime
    transcript_segment: Optional[str] = None


@dataclass
class CoachingRecommendation:
    """Coaching recommendation for agent"""
    agent_id: str
    recommendation_type: str  # skill_gap, compliance, communication, efficiency
    priority: str  # low, medium, high, critical
    description: str
    suggested_training: List[str]
    expected_improvement: str
    deadline: Optional[datetime] = None


class QualityManagementEngine:
    """
    Comprehensive quality management with automated scoring and coaching
    """

    # Compliance requirements
    REQUIRED_PHRASES = {
        "greeting": [
            "hello", "hi", "good morning", "good afternoon", "good evening",
            "thank you for", "thanks for calling", "welcome"
        ],
        "identification": [
            "my name is", "this is", "i'm", "speaking with"
        ],
        "data_protection": [
            "verify", "security", "authenticate", "confirm your"
        ],
        "closing": [
            "is there anything else", "anything else i can help",
            "have a great day", "thank you for", "thanks for calling"
        ]
    }

    # Prohibited words/phrases
    PROHIBITED_PHRASES = [
        "i don't know", "that's not my job", "i can't help",
        "that's impossible", "you're wrong", "calm down",
        "there's nothing i can do", "it's not our fault"
    ]

    # Quality indicators
    POSITIVE_INDICATORS = [
        "absolutely", "certainly", "definitely", "i understand",
        "i'll be happy to", "let me help", "i appreciate",
        "thank you for your patience", "great question"
    ]

    def __init__(self):
        self.min_quality_score = 70.0  # Minimum acceptable score

    def score_interaction(
        self,
        interaction_id: str,
        transcript: List[Dict],
        duration_seconds: int,
        customer_satisfaction: Optional[float],
        is_resolved: bool,
        sentiment_data: Optional[Dict] = None
    ) -> QualityScore:
        """
        Score interaction across multiple quality dimensions
        """
        # Extract agent transcript
        agent_messages = [
            msg for msg in transcript
            if msg.get("speaker") == "agent"
        ]

        # Calculate component scores
        compliance_score = self._calculate_compliance_score(agent_messages)
        communication_score = self._calculate_communication_quality(agent_messages, sentiment_data)
        resolution_score = self._calculate_resolution_effectiveness(
            is_resolved, duration_seconds, len(transcript)
        )
        csat_score = self._normalize_csat_score(customer_satisfaction)

        # Weighted overall score
        overall_score = (
            compliance_score * 0.25 +
            communication_score * 0.25 +
            resolution_score * 0.25 +
            csat_score * 0.25
        )

        # Identify areas for improvement
        areas_for_improvement = self._identify_improvement_areas(
            compliance_score,
            communication_score,
            resolution_score,
            csat_score,
            agent_messages
        )

        # Generate coaching recommendations
        coaching_recommendations = self._generate_coaching_recommendations(
            areas_for_improvement,
            overall_score,
            agent_messages
        )

        return QualityScore(
            interaction_id=interaction_id,
            overall_score=round(overall_score, 2),
            compliance_score=round(compliance_score, 2),
            customer_satisfaction_score=round(csat_score, 2),
            resolution_effectiveness=round(resolution_score, 2),
            communication_quality=round(communication_score, 2),
            areas_for_improvement=areas_for_improvement,
            coaching_recommendations=coaching_recommendations
        )

    def check_compliance(
        self,
        transcript: List[Dict],
        interaction_metadata: Dict
    ) -> Tuple[bool, List[ComplianceViolation]]:
        """
        Check interaction for compliance violations
        """
        violations = []

        # Extract agent messages
        agent_messages = [
            msg for msg in transcript
            if msg.get("speaker") == "agent"
        ]

        if not agent_messages:
            return True, []

        # Combine all agent text
        full_text = " ".join([msg.get("text", "").lower() for msg in agent_messages])

        # Check for required elements
        violations.extend(self._check_required_elements(agent_messages, full_text))

        # Check for prohibited phrases
        violations.extend(self._check_prohibited_phrases(agent_messages, full_text))

        # Check for data protection compliance
        if interaction_metadata.get("contains_pii"):
            violations.extend(self._check_data_protection(agent_messages))

        # Check for escalation compliance
        if interaction_metadata.get("was_escalated"):
            violations.extend(self._check_escalation_compliance(agent_messages))

        is_compliant = len([v for v in violations if v.severity in ["high", "critical"]]) == 0

        return is_compliant, violations

    def generate_agent_coaching(
        self,
        agent_id: str,
        recent_scores: List[QualityScore],
        performance_metrics: Dict
    ) -> List[CoachingRecommendation]:
        """
        Generate personalized coaching recommendations for agent
        """
        recommendations = []

        if not recent_scores:
            return recommendations

        # Analyze score trends
        avg_overall = sum(s.overall_score for s in recent_scores) / len(recent_scores)
        avg_compliance = sum(s.compliance_score for s in recent_scores) / len(recent_scores)
        avg_communication = sum(s.communication_quality for s in recent_scores) / len(recent_scores)
        avg_resolution = sum(s.resolution_effectiveness for s in recent_scores) / len(recent_scores)

        # Identify weak areas
        if avg_compliance < 80:
            recommendations.append(
                CoachingRecommendation(
                    agent_id=agent_id,
                    recommendation_type="compliance",
                    priority="high" if avg_compliance < 70 else "medium",
                    description="Compliance score is below target. Focus on required script elements.",
                    suggested_training=[
                        "Compliance and Regulatory Requirements",
                        "Call Flow and Script Adherence",
                        "Data Protection Best Practices"
                    ],
                    expected_improvement="Increase compliance score by 15 points within 2 weeks"
                )
            )

        if avg_communication < 75:
            recommendations.append(
                CoachingRecommendation(
                    agent_id=agent_id,
                    recommendation_type="communication",
                    priority="high",
                    description="Communication quality needs improvement. Focus on active listening and empathy.",
                    suggested_training=[
                        "Active Listening Techniques",
                        "Empathy in Customer Service",
                        "Clear and Concise Communication"
                    ],
                    expected_improvement="Improve communication score by 20 points within 3 weeks"
                )
            )

        if avg_resolution < 80:
            recommendations.append(
                CoachingRecommendation(
                    agent_id=agent_id,
                    recommendation_type="efficiency",
                    priority="medium",
                    description="Resolution effectiveness can be improved. Work on problem-solving skills.",
                    suggested_training=[
                        "Advanced Troubleshooting",
                        "Product Knowledge Deep Dive",
                        "First Call Resolution Strategies"
                    ],
                    expected_improvement="Increase FCR rate by 15% within 1 month"
                )
            )

        # Check for performance trends
        if len(recent_scores) >= 5:
            recent_trend = sum(s.overall_score for s in recent_scores[-3:]) / 3
            older_trend = sum(s.overall_score for s in recent_scores[:3]) / 3

            if recent_trend < older_trend - 5:
                recommendations.append(
                    CoachingRecommendation(
                        agent_id=agent_id,
                        recommendation_type="performance_decline",
                        priority="high",
                        description="Performance is declining. Schedule 1-on-1 coaching session.",
                        suggested_training=[
                            "Performance Improvement Plan",
                            "Stress Management",
                            "Refresher Training"
                        ],
                        expected_improvement="Stabilize and improve scores within 2 weeks"
                    )
                )

        return recommendations

    # Private helper methods

    def _calculate_compliance_score(self, agent_messages: List[Dict]) -> float:
        """Calculate compliance score based on required elements"""
        if not agent_messages:
            return 0.0

        full_text = " ".join([msg.get("text", "").lower() for msg in agent_messages])

        score = 100.0
        deductions = 0

        # Check for required elements
        for element, phrases in self.REQUIRED_PHRASES.items():
            if not any(phrase in full_text for phrase in phrases):
                deductions += 15  # 15 points per missing element

        # Check for prohibited phrases
        for phrase in self.PROHIBITED_PHRASES:
            if phrase in full_text:
                deductions += 10  # 10 points per prohibited phrase

        score = max(0, score - deductions)
        return score

    def _calculate_communication_quality(
        self,
        agent_messages: List[Dict],
        sentiment_data: Optional[Dict]
    ) -> float:
        """Calculate communication quality score"""
        if not agent_messages:
            return 0.0

        score = 50.0  # Base score

        full_text = " ".join([msg.get("text", "").lower() for msg in agent_messages])

        # Positive indicators
        positive_count = sum(1 for phrase in self.POSITIVE_INDICATORS if phrase in full_text)
        score += min(positive_count * 5, 30)  # Up to 30 points

        # Message clarity (not too short, not too long)
        avg_length = sum(len(msg.get("text", "").split()) for msg in agent_messages) / len(agent_messages)
        if 10 <= avg_length <= 50:
            score += 10

        # Sentiment consideration
        if sentiment_data:
            if sentiment_data.get("overall_sentiment", 0) > 0.5:
                score += 10

        return min(100.0, score)

    def _calculate_resolution_effectiveness(
        self,
        is_resolved: bool,
        duration_seconds: int,
        message_count: int
    ) -> float:
        """Calculate resolution effectiveness score"""
        score = 0.0

        # Resolution status (most important)
        if is_resolved:
            score += 60
        else:
            score += 20  # Partial credit if not resolved

        # Efficiency - optimal duration
        if duration_seconds < 300:  # Under 5 minutes
            score += 20
        elif duration_seconds < 600:  # Under 10 minutes
            score += 15
        elif duration_seconds < 900:  # Under 15 minutes
            score += 10
        else:
            score += 5

        # Message efficiency
        if message_count < 10:
            score += 20
        elif message_count < 20:
            score += 15
        elif message_count < 30:
            score += 10
        else:
            score += 5

        return min(100.0, score)

    def _normalize_csat_score(self, csat: Optional[float]) -> float:
        """Normalize CSAT score to 0-100 scale"""
        if csat is None:
            return 50.0  # Neutral score if no CSAT

        # Assuming CSAT is on 1-5 scale
        if 1 <= csat <= 5:
            return (csat - 1) * 25  # Convert to 0-100

        # If already 0-100
        return csat

    def _identify_improvement_areas(
        self,
        compliance_score: float,
        communication_score: float,
        resolution_score: float,
        csat_score: float,
        agent_messages: List[Dict]
    ) -> List[str]:
        """Identify specific areas needing improvement"""
        areas = []

        if compliance_score < 80:
            areas.append("Compliance adherence - missing required script elements")

        if communication_score < 75:
            areas.append("Communication quality - use more positive language and empathy")

        if resolution_score < 75:
            areas.append("Resolution effectiveness - improve first-call resolution rate")

        if csat_score < 60:
            areas.append("Customer satisfaction - focus on meeting customer expectations")

        # Check for specific issues
        full_text = " ".join([msg.get("text", "").lower() for msg in agent_messages])

        if any(phrase in full_text for phrase in self.PROHIBITED_PHRASES):
            areas.append("Avoid negative phrases and maintain professional language")

        if len(agent_messages) > 25:
            areas.append("Improve efficiency - reduce number of back-and-forth messages")

        return areas or ["Continue maintaining high quality standards"]

    def _generate_coaching_recommendations(
        self,
        areas_for_improvement: List[str],
        overall_score: float,
        agent_messages: List[Dict]
    ) -> List[str]:
        """Generate specific coaching recommendations"""
        recommendations = []

        if overall_score < 70:
            recommendations.append("Schedule immediate 1-on-1 coaching session to address performance gaps")

        if "compliance" in " ".join(areas_for_improvement).lower():
            recommendations.append("Review compliance training materials and script requirements")

        if "communication" in " ".join(areas_for_improvement).lower():
            recommendations.append("Practice active listening and empathy exercises")

        if "resolution" in " ".join(areas_for_improvement).lower():
            recommendations.append("Attend advanced troubleshooting workshop")

        if "customer satisfaction" in " ".join(areas_for_improvement).lower():
            recommendations.append("Shadow high-performing agents to learn best practices")

        if not recommendations:
            recommendations.append("Maintain current performance standards and share best practices with team")

        return recommendations

    def _check_required_elements(
        self,
        agent_messages: List[Dict],
        full_text: str
    ) -> List[ComplianceViolation]:
        """Check for required script elements"""
        violations = []

        for element, phrases in self.REQUIRED_PHRASES.items():
            if not any(phrase in full_text for phrase in phrases):
                violations.append(
                    ComplianceViolation(
                        violation_type=f"missing_{element}",
                        severity="medium",
                        description=f"Required {element} element not found in conversation",
                        timestamp=datetime.utcnow()
                    )
                )

        return violations

    def _check_prohibited_phrases(
        self,
        agent_messages: List[Dict],
        full_text: str
    ) -> List[ComplianceViolation]:
        """Check for prohibited phrases"""
        violations = []

        for phrase in self.PROHIBITED_PHRASES:
            if phrase in full_text:
                # Find which message contains it
                for msg in agent_messages:
                    if phrase in msg.get("text", "").lower():
                        violations.append(
                            ComplianceViolation(
                                violation_type="prohibited_phrase",
                                severity="high",
                                description=f"Used prohibited phrase: '{phrase}'",
                                timestamp=msg.get("timestamp", datetime.utcnow()),
                                transcript_segment=msg.get("text")
                            )
                        )
                        break

        return violations

    def _check_data_protection(self, agent_messages: List[Dict]) -> List[ComplianceViolation]:
        """Check for data protection compliance"""
        violations = []

        full_text = " ".join([msg.get("text", "").lower() for msg in agent_messages])

        # Check if verification was performed
        verification_phrases = ["verify", "confirm", "authenticate", "security"]
        if not any(phrase in full_text for phrase in verification_phrases):
            violations.append(
                ComplianceViolation(
                    violation_type="missing_verification",
                    severity="critical",
                    description="Failed to verify customer identity before discussing sensitive information",
                    timestamp=datetime.utcnow()
                )
            )

        return violations

    def _check_escalation_compliance(self, agent_messages: List[Dict]) -> List[ComplianceViolation]:
        """Check for proper escalation procedures"""
        violations = []

        full_text = " ".join([msg.get("text", "").lower() for msg in agent_messages])

        escalation_phrases = ["transfer", "supervisor", "manager", "escalate"]
        if any(phrase in full_text for phrase in escalation_phrases):
            # Check if proper explanation was given
            explanation_phrases = ["let me connect you", "i'll transfer you", "speak with"]
            if not any(phrase in full_text for phrase in explanation_phrases):
                violations.append(
                    ComplianceViolation(
                        violation_type="improper_escalation",
                        severity="medium",
                        description="Escalation occurred without proper customer notification",
                        timestamp=datetime.utcnow()
                    )
                )

        return violations


# Global quality management engine
_quality_engine: Optional[QualityManagementEngine] = None


def get_quality_engine() -> QualityManagementEngine:
    """Get or create the global quality management engine"""
    global _quality_engine
    if _quality_engine is None:
        _quality_engine = QualityManagementEngine()
    return _quality_engine
