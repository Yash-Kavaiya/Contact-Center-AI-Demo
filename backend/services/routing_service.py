"""
Intelligent Routing Service - Emotion-aware agent matching
Routes customers to best-matched agents based on skills, emotional compatibility, and availability
"""

import os
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import logging
from datetime import datetime
import random

logger = logging.getLogger(__name__)


class RoutingStrategy(str, Enum):
    """Routing strategies"""
    SKILL_BASED = "skill_based"
    EMOTION_AWARE = "emotion_aware"
    ROUND_ROBIN = "round_robin"
    LEAST_OCCUPIED = "least_occupied"
    PREDICTIVE = "predictive"


@dataclass
class AgentScore:
    """Agent matching score"""
    agent_id: str
    overall_score: float
    skill_score: float
    emotion_score: float
    availability_score: float
    historical_score: float
    estimated_wait_time: int  # seconds
    routing_reason: str


class IntelligentRouter:
    """
    Advanced routing engine with multi-factor agent matching
    """

    def __init__(self):
        self.default_strategy = RoutingStrategy.EMOTION_AWARE

    def route_interaction(
        self,
        customer_id: str,
        required_skills: List[str],
        customer_emotion: str,
        customer_patience_level: float,
        priority: int,
        channel: str,
        available_agents: List[Dict],
        strategy: Optional[RoutingStrategy] = None
    ) -> Optional[AgentScore]:
        """
        Route interaction to best-matched agent

        Args:
            customer_id: Customer identifier
            required_skills: List of required skills
            customer_emotion: Current emotional state
            customer_patience_level: Patience level (0.0-1.0)
            priority: Interaction priority (1-5)
            channel: Communication channel
            available_agents: List of available agents with their attributes
            strategy: Routing strategy to use

        Returns:
            AgentScore with best matched agent or None if no agent available
        """
        if not available_agents:
            logger.warning("No available agents for routing")
            return None

        strategy = strategy or self.default_strategy

        if strategy == RoutingStrategy.EMOTION_AWARE:
            return self._emotion_aware_routing(
                customer_id,
                required_skills,
                customer_emotion,
                customer_patience_level,
                priority,
                channel,
                available_agents
            )
        elif strategy == RoutingStrategy.SKILL_BASED:
            return self._skill_based_routing(
                required_skills,
                available_agents
            )
        elif strategy == RoutingStrategy.LEAST_OCCUPIED:
            return self._least_occupied_routing(available_agents)
        else:
            return self._round_robin_routing(available_agents)

    def _emotion_aware_routing(
        self,
        customer_id: str,
        required_skills: List[str],
        customer_emotion: str,
        customer_patience_level: float,
        priority: int,
        channel: str,
        available_agents: List[Dict]
    ) -> Optional[AgentScore]:
        """
        Advanced emotion-aware routing algorithm
        Matches agents based on emotional compatibility, skills, and historical performance
        """
        agent_scores = []

        for agent in available_agents:
            # Calculate individual scores
            skill_score = self._calculate_skill_match(
                required_skills,
                agent.get("skills", {})
            )

            emotion_score = self._calculate_emotional_compatibility(
                customer_emotion,
                customer_patience_level,
                agent.get("emotional_profile", {})
            )

            availability_score = self._calculate_availability_score(
                agent.get("current_interactions", 0),
                agent.get("max_interactions", 1),
                agent.get("preferred_channels", []),
                channel
            )

            historical_score = self._calculate_historical_performance(
                agent.get("performance_metrics", {})
            )

            # Calculate weighted overall score
            overall_score = (
                skill_score * 0.35 +
                emotion_score * 0.30 +
                availability_score * 0.20 +
                historical_score * 0.15
            )

            # Priority adjustment
            if priority >= 4:  # High priority
                overall_score *= 1.1

            # Estimate wait time
            estimated_wait_time = self._estimate_wait_time(
                agent.get("current_interactions", 0),
                agent.get("avg_handle_time", 300),
                priority
            )

            # Generate routing reason
            routing_reason = self._generate_routing_reason(
                skill_score,
                emotion_score,
                availability_score,
                historical_score
            )

            agent_scores.append(
                AgentScore(
                    agent_id=agent.get("id"),
                    overall_score=overall_score,
                    skill_score=skill_score,
                    emotion_score=emotion_score,
                    availability_score=availability_score,
                    historical_score=historical_score,
                    estimated_wait_time=estimated_wait_time,
                    routing_reason=routing_reason
                )
            )

        # Sort by overall score and return best match
        agent_scores.sort(key=lambda x: x.overall_score, reverse=True)

        if agent_scores:
            best_match = agent_scores[0]
            logger.info(
                f"Routed customer {customer_id} to agent {best_match.agent_id} "
                f"(score: {best_match.overall_score:.2f})"
            )
            return best_match

        return None

    def _calculate_skill_match(
        self,
        required_skills: List[str],
        agent_skills: Dict
    ) -> float:
        """
        Calculate how well agent skills match requirements
        Returns score from 0.0 to 1.0
        """
        if not required_skills:
            return 1.0  # No specific skills required

        technical_skills = agent_skills.get("technical_skills", [])
        language_skills = agent_skills.get("language_skills", [])
        skill_levels = agent_skills.get("skill_levels", {})

        all_agent_skills = technical_skills + language_skills

        # Check how many required skills the agent has
        matched_skills = [
            skill for skill in required_skills
            if skill.lower() in [s.lower() for s in all_agent_skills]
        ]

        if not matched_skills:
            return 0.0

        # Base match score
        match_ratio = len(matched_skills) / len(required_skills)

        # Adjust based on proficiency levels
        proficiency_bonus = 0.0
        for skill in matched_skills:
            proficiency = skill_levels.get(skill, 0.5)
            proficiency_bonus += proficiency

        if matched_skills:
            proficiency_bonus /= len(matched_skills)

        # Combine match ratio with proficiency
        final_score = (match_ratio * 0.7) + (proficiency_bonus * 0.3)

        return min(final_score, 1.0)

    def _calculate_emotional_compatibility(
        self,
        customer_emotion: str,
        customer_patience: float,
        agent_emotional_profile: Dict
    ) -> float:
        """
        Calculate emotional compatibility between customer and agent
        Returns score from 0.0 to 1.0
        """
        agent_patience = agent_emotional_profile.get("patience_level", 0.5)
        agent_empathy = agent_emotional_profile.get("empathy_score", 0.5)
        agent_stress_tolerance = agent_emotional_profile.get("stress_tolerance", 0.5)

        # Emotion-specific matching logic
        emotion_requirements = {
            "angry": {
                "min_patience": 0.7,
                "min_empathy": 0.6,
                "min_stress_tolerance": 0.7
            },
            "frustrated": {
                "min_patience": 0.6,
                "min_empathy": 0.6,
                "min_stress_tolerance": 0.6
            },
            "confused": {
                "min_patience": 0.7,
                "min_empathy": 0.5,
                "min_stress_tolerance": 0.4
            },
            "anxious": {
                "min_patience": 0.5,
                "min_empathy": 0.7,
                "min_stress_tolerance": 0.5
            },
            "calm": {
                "min_patience": 0.3,
                "min_empathy": 0.3,
                "min_stress_tolerance": 0.3
            },
            "satisfied": {
                "min_patience": 0.3,
                "min_empathy": 0.4,
                "min_stress_tolerance": 0.3
            }
        }

        requirements = emotion_requirements.get(
            customer_emotion.lower(),
            {"min_patience": 0.5, "min_empathy": 0.5, "min_stress_tolerance": 0.5}
        )

        # Calculate compatibility scores
        patience_score = self._score_requirement(
            agent_patience,
            requirements["min_patience"]
        )
        empathy_score = self._score_requirement(
            agent_empathy,
            requirements["min_empathy"]
        )
        stress_score = self._score_requirement(
            agent_stress_tolerance,
            requirements["min_stress_tolerance"]
        )

        # Low customer patience requires higher agent patience
        if customer_patience < 0.3:
            patience_score *= 1.2  # Boost importance

        # Weighted average
        compatibility = (
            patience_score * 0.4 +
            empathy_score * 0.4 +
            stress_score * 0.2
        )

        return min(compatibility, 1.0)

    def _score_requirement(self, agent_value: float, min_required: float) -> float:
        """Score how well agent meets a requirement"""
        if agent_value >= min_required:
            # Exceeds requirement
            excess = agent_value - min_required
            return 0.8 + (excess * 0.4)  # Bonus for exceeding
        else:
            # Below requirement - penalize
            deficit = min_required - agent_value
            return max(0.0, 0.8 - (deficit * 1.5))

    def _calculate_availability_score(
        self,
        current_interactions: int,
        max_interactions: int,
        preferred_channels: List[str],
        channel: str
    ) -> float:
        """Calculate agent availability score"""
        if current_interactions >= max_interactions:
            return 0.0

        # Base availability
        utilization = current_interactions / max_interactions
        availability = 1.0 - utilization

        # Channel preference bonus
        channel_bonus = 0.0
        if channel in preferred_channels:
            channel_bonus = 0.2

        return min(availability + channel_bonus, 1.0)

    def _calculate_historical_performance(
        self,
        performance_metrics: Dict
    ) -> float:
        """Calculate score based on historical performance"""
        fcr_rate = performance_metrics.get("first_call_resolution_rate", 0.5)
        csat_avg = performance_metrics.get("customer_satisfaction_avg", 3.0) / 5.0
        quality_avg = performance_metrics.get("quality_score_avg", 50.0) / 100.0

        # Weighted performance score
        performance_score = (
            fcr_rate * 0.4 +
            csat_avg * 0.4 +
            quality_avg * 0.2
        )

        return performance_score

    def _estimate_wait_time(
        self,
        current_interactions: int,
        avg_handle_time: int,
        priority: int
    ) -> int:
        """Estimate wait time in seconds"""
        if current_interactions == 0:
            return 0

        # Base estimate: partial handle time for current interaction
        base_wait = int(avg_handle_time * 0.5 * current_interactions)

        # Priority adjustment (higher priority = lower wait)
        priority_factor = max(0.5, (6 - priority) / 5)
        estimated_wait = int(base_wait * priority_factor)

        return max(0, estimated_wait)

    def _generate_routing_reason(
        self,
        skill_score: float,
        emotion_score: float,
        availability_score: float,
        historical_score: float
    ) -> str:
        """Generate human-readable routing reason"""
        reasons = []

        if skill_score > 0.8:
            reasons.append("excellent skill match")
        elif skill_score > 0.6:
            reasons.append("good skill match")

        if emotion_score > 0.8:
            reasons.append("high emotional compatibility")
        elif emotion_score > 0.6:
            reasons.append("emotional compatibility")

        if availability_score > 0.8:
            reasons.append("immediately available")

        if historical_score > 0.8:
            reasons.append("strong performance history")

        if not reasons:
            reasons.append("best available match")

        return " and ".join(reasons).capitalize()

    def _skill_based_routing(
        self,
        required_skills: List[str],
        available_agents: List[Dict]
    ) -> Optional[AgentScore]:
        """Simple skill-based routing"""
        best_agent = None
        best_score = 0.0

        for agent in available_agents:
            skill_score = self._calculate_skill_match(
                required_skills,
                agent.get("skills", {})
            )

            if skill_score > best_score:
                best_score = skill_score
                best_agent = agent

        if best_agent:
            return AgentScore(
                agent_id=best_agent.get("id"),
                overall_score=best_score,
                skill_score=best_score,
                emotion_score=0.0,
                availability_score=1.0,
                historical_score=0.0,
                estimated_wait_time=0,
                routing_reason="Best skill match"
            )

        return None

    def _least_occupied_routing(
        self,
        available_agents: List[Dict]
    ) -> Optional[AgentScore]:
        """Route to agent with least interactions"""
        if not available_agents:
            return None

        best_agent = min(
            available_agents,
            key=lambda a: a.get("current_interactions", 0)
        )

        return AgentScore(
            agent_id=best_agent.get("id"),
            overall_score=1.0,
            skill_score=0.0,
            emotion_score=0.0,
            availability_score=1.0,
            historical_score=0.0,
            estimated_wait_time=0,
            routing_reason="Least occupied agent"
        )

    def _round_robin_routing(
        self,
        available_agents: List[Dict]
    ) -> Optional[AgentScore]:
        """Simple round-robin routing"""
        if not available_agents:
            return None

        # Select random available agent
        selected_agent = random.choice(available_agents)

        return AgentScore(
            agent_id=selected_agent.get("id"),
            overall_score=1.0,
            skill_score=0.0,
            emotion_score=0.0,
            availability_score=1.0,
            historical_score=0.0,
            estimated_wait_time=0,
            routing_reason="Round-robin assignment"
        )


# Global router instance
_router: Optional[IntelligentRouter] = None


def get_router() -> IntelligentRouter:
    """Get or create the global router instance"""
    global _router
    if _router is None:
        _router = IntelligentRouter()
    return _router
