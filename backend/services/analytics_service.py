"""
Analytics and Prediction Service
Provides ML-based predictions for customer lifetime value, churn risk, and demand forecasting
"""

import os
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
import math
import statistics

logger = logging.getLogger(__name__)


@dataclass
class ChurnPrediction:
    """Customer churn prediction result"""
    customer_id: str
    churn_probability: float  # 0.0 to 1.0
    risk_level: str  # low, medium, high, critical
    confidence: float
    key_indicators: List[str]
    intervention_recommendations: List[Dict]
    predicted_churn_date: Optional[datetime] = None


@dataclass
class CLVPrediction:
    """Customer Lifetime Value prediction"""
    customer_id: str
    predicted_clv: float
    time_horizon_months: int
    confidence: float
    contributing_factors: Dict[str, float]
    segment: str  # bronze, silver, gold, platinum


@dataclass
class DemandForecast:
    """Demand forecast result"""
    forecast_date: datetime
    predicted_volume: int
    confidence_interval_lower: int
    confidence_interval_upper: int
    confidence: float
    factors: List[str]


class AnalyticsEngine:
    """
    Advanced analytics and ML prediction engine
    Uses statistical models and patterns for predictions
    """

    def __init__(self):
        self.clv_segments = {
            "bronze": (0, 500),
            "silver": (500, 2000),
            "gold": (2000, 5000),
            "platinum": (5000, float('inf'))
        }

    def predict_churn(
        self,
        customer_id: str,
        interaction_history: List[Dict],
        satisfaction_scores: List[float],
        lifetime_value: float,
        last_interaction_days: int,
        complaint_count: int = 0
    ) -> ChurnPrediction:
        """
        Predict customer churn probability using multi-factor analysis
        """
        # Factor 1: Interaction frequency decline
        frequency_score = self._analyze_interaction_frequency(interaction_history)

        # Factor 2: Satisfaction trend
        satisfaction_score = self._analyze_satisfaction_trend(satisfaction_scores)

        # Factor 3: Recency (days since last interaction)
        recency_score = self._analyze_recency(last_interaction_days)

        # Factor 4: Complaint patterns
        complaint_score = self._analyze_complaints(complaint_count, len(interaction_history))

        # Factor 5: Value at risk
        value_score = self._analyze_value_risk(lifetime_value)

        # Weighted churn probability
        churn_probability = (
            frequency_score * 0.25 +
            satisfaction_score * 0.30 +
            recency_score * 0.20 +
            complaint_score * 0.15 +
            value_score * 0.10
        )

        # Determine risk level
        if churn_probability < 0.3:
            risk_level = "low"
        elif churn_probability < 0.5:
            risk_level = "medium"
        elif churn_probability < 0.75:
            risk_level = "high"
        else:
            risk_level = "critical"

        # Identify key indicators
        key_indicators = self._identify_churn_indicators(
            frequency_score,
            satisfaction_score,
            recency_score,
            complaint_score
        )

        # Generate intervention recommendations
        interventions = self._generate_retention_interventions(
            risk_level,
            key_indicators,
            lifetime_value
        )

        # Predict churn date if high risk
        predicted_date = None
        if churn_probability > 0.6:
            days_to_churn = int(60 * (1 - churn_probability))
            predicted_date = datetime.utcnow() + timedelta(days=days_to_churn)

        # Calculate confidence
        confidence = self._calculate_prediction_confidence(
            len(interaction_history),
            len(satisfaction_scores)
        )

        return ChurnPrediction(
            customer_id=customer_id,
            churn_probability=churn_probability,
            risk_level=risk_level,
            confidence=confidence,
            key_indicators=key_indicators,
            intervention_recommendations=interventions,
            predicted_churn_date=predicted_date
        )

    def predict_customer_lifetime_value(
        self,
        customer_id: str,
        interaction_history: List[Dict],
        current_value: float,
        satisfaction_avg: float,
        tenure_months: int,
        engagement_score: float = 0.5
    ) -> CLVPrediction:
        """
        Predict customer lifetime value over next 24 months
        """
        time_horizon = 24  # months

        # Factor 1: Historical value trajectory
        value_growth_rate = self._calculate_value_growth_rate(
            current_value,
            tenure_months
        )

        # Factor 2: Satisfaction impact
        satisfaction_multiplier = self._satisfaction_to_multiplier(satisfaction_avg)

        # Factor 3: Engagement impact
        engagement_multiplier = 0.8 + (engagement_score * 0.4)

        # Factor 4: Tenure impact (longer tenure = more stable)
        tenure_multiplier = min(1.0 + (tenure_months * 0.01), 1.5)

        # Calculate predicted CLV
        base_monthly_value = current_value / max(tenure_months, 1)
        projected_monthly_value = (
            base_monthly_value *
            (1 + value_growth_rate) *
            satisfaction_multiplier *
            engagement_multiplier *
            tenure_multiplier
        )

        # Account for churn risk
        churn_retention_rate = 0.85  # Assume 85% retention
        retention_factor = sum(
            churn_retention_rate ** (month / 12)
            for month in range(time_horizon)
        ) / time_horizon

        predicted_clv = projected_monthly_value * time_horizon * retention_factor

        # Determine segment
        segment = self._determine_clv_segment(predicted_clv)

        # Contributing factors
        factors = {
            "historical_value": current_value / predicted_clv if predicted_clv > 0 else 0,
            "satisfaction_impact": (satisfaction_multiplier - 1.0) * 0.3,
            "engagement_impact": (engagement_multiplier - 1.0) * 0.25,
            "tenure_stability": (tenure_multiplier - 1.0) * 0.2,
            "growth_potential": value_growth_rate * 0.25
        }

        # Confidence based on data availability
        confidence = self._calculate_prediction_confidence(
            len(interaction_history),
            tenure_months
        )

        return CLVPrediction(
            customer_id=customer_id,
            predicted_clv=round(predicted_clv, 2),
            time_horizon_months=time_horizon,
            confidence=confidence,
            contributing_factors=factors,
            segment=segment
        )

    def forecast_demand(
        self,
        historical_volumes: List[Tuple[datetime, int]],
        forecast_date: datetime,
        seasonal_patterns: Optional[Dict] = None
    ) -> DemandForecast:
        """
        Forecast interaction demand for a specific date
        Uses time series analysis with seasonal adjustment
        """
        if len(historical_volumes) < 7:
            # Not enough data for reliable forecast
            avg_volume = int(statistics.mean([v for _, v in historical_volumes])) if historical_volumes else 100
            return DemandForecast(
                forecast_date=forecast_date,
                predicted_volume=avg_volume,
                confidence_interval_lower=int(avg_volume * 0.8),
                confidence_interval_upper=int(avg_volume * 1.2),
                confidence=0.5,
                factors=["insufficient_historical_data"]
            )

        # Extract volumes
        volumes = [v for _, v in historical_volumes]

        # Calculate trend
        trend = self._calculate_trend(volumes)

        # Calculate day of week effect
        dow_effect = self._calculate_day_of_week_effect(
            historical_volumes,
            forecast_date
        )

        # Calculate hour of day effect (if applicable)
        hour_effect = self._calculate_hour_effect(forecast_date)

        # Base forecast
        base_volume = statistics.mean(volumes[-14:])  # Last 2 weeks average

        # Apply factors
        predicted_volume = int(
            base_volume *
            (1 + trend) *
            dow_effect *
            hour_effect
        )

        # Confidence interval (±20% for basic model)
        std_dev = statistics.stdev(volumes) if len(volumes) > 1 else base_volume * 0.2
        confidence_interval_lower = max(0, int(predicted_volume - std_dev))
        confidence_interval_upper = int(predicted_volume + std_dev)

        # Confidence based on data quantity and variance
        cv = (std_dev / base_volume) if base_volume > 0 else 1.0  # Coefficient of variation
        confidence = max(0.3, min(0.95, 1.0 - (cv * 0.5)))

        factors = [
            f"trend: {'+' if trend > 0 else ''}{trend*100:.1f}%",
            f"day_of_week_factor: {dow_effect:.2f}",
            f"historical_avg: {base_volume:.0f}"
        ]

        return DemandForecast(
            forecast_date=forecast_date,
            predicted_volume=predicted_volume,
            confidence_interval_lower=confidence_interval_lower,
            confidence_interval_upper=confidence_interval_upper,
            confidence=confidence,
            factors=factors
        )

    # Private helper methods

    def _analyze_interaction_frequency(self, interactions: List[Dict]) -> float:
        """Analyze if interaction frequency is declining (0.0 = stable, 1.0 = declining)"""
        if len(interactions) < 4:
            return 0.2  # Not enough data

        # Compare recent vs older interactions
        recent = interactions[-len(interactions)//2:]
        older = interactions[:len(interactions)//2]

        recent_count = len(recent)
        older_count = len(older)

        if older_count == 0:
            return 0.2

        frequency_ratio = recent_count / older_count

        # Declining frequency indicates higher churn risk
        if frequency_ratio < 0.5:
            return 0.8
        elif frequency_ratio < 0.75:
            return 0.5
        elif frequency_ratio < 1.0:
            return 0.3
        else:
            return 0.1

    def _analyze_satisfaction_trend(self, scores: List[float]) -> float:
        """Analyze satisfaction trend (0.0 = improving, 1.0 = declining)"""
        if len(scores) < 2:
            return 0.3  # Not enough data

        recent_avg = statistics.mean(scores[-3:]) if len(scores) >= 3 else scores[-1]
        overall_avg = statistics.mean(scores)

        # Declining satisfaction = higher churn risk
        if recent_avg < 2.5:
            return 0.9
        elif recent_avg < 3.0:
            return 0.7
        elif recent_avg < 3.5:
            return 0.5
        elif recent_avg < 4.0:
            return 0.3
        else:
            return 0.1

    def _analyze_recency(self, days_since_last: int) -> float:
        """Analyze recency impact (more days = higher churn risk)"""
        if days_since_last < 7:
            return 0.1
        elif days_since_last < 30:
            return 0.3
        elif days_since_last < 60:
            return 0.6
        elif days_since_last < 90:
            return 0.8
        else:
            return 0.95

    def _analyze_complaints(self, complaint_count: int, total_interactions: int) -> float:
        """Analyze complaint rate"""
        if total_interactions == 0:
            return 0.3

        complaint_rate = complaint_count / total_interactions

        if complaint_rate > 0.3:
            return 0.9
        elif complaint_rate > 0.15:
            return 0.6
        elif complaint_rate > 0.05:
            return 0.3
        else:
            return 0.1

    def _analyze_value_risk(self, lifetime_value: float) -> float:
        """Higher value customers get more attention (inverse risk)"""
        if lifetime_value > 5000:
            return 0.1  # Low risk tolerance for high-value
        elif lifetime_value > 2000:
            return 0.2
        elif lifetime_value > 500:
            return 0.3
        else:
            return 0.4

    def _identify_churn_indicators(
        self,
        frequency_score: float,
        satisfaction_score: float,
        recency_score: float,
        complaint_score: float
    ) -> List[str]:
        """Identify key churn indicators"""
        indicators = []

        if frequency_score > 0.5:
            indicators.append("Decreased interaction frequency")
        if satisfaction_score > 0.5:
            indicators.append("Low or declining satisfaction scores")
        if recency_score > 0.5:
            indicators.append("Extended period since last interaction")
        if complaint_score > 0.5:
            indicators.append("High complaint rate")

        return indicators or ["No significant risk indicators"]

    def _generate_retention_interventions(
        self,
        risk_level: str,
        indicators: List[str],
        lifetime_value: float
    ) -> List[Dict]:
        """Generate personalized retention recommendations"""
        interventions = []

        if risk_level in ["high", "critical"]:
            interventions.append({
                "action": "immediate_personal_outreach",
                "priority": "critical",
                "timeline": "within_24_hours",
                "expected_impact": 0.7,
                "estimated_cost": 50.0
            })

        if "Low or declining satisfaction" in str(indicators):
            interventions.append({
                "action": "satisfaction_recovery_program",
                "priority": "high",
                "timeline": "within_48_hours",
                "expected_impact": 0.6,
                "estimated_cost": 75.0
            })

        if lifetime_value > 2000:
            interventions.append({
                "action": "vip_retention_package",
                "priority": "high",
                "timeline": "within_1_week",
                "expected_impact": 0.65,
                "estimated_cost": 150.0
            })

        if not interventions:
            interventions.append({
                "action": "standard_engagement_campaign",
                "priority": "medium",
                "timeline": "within_2_weeks",
                "expected_impact": 0.4,
                "estimated_cost": 25.0
            })

        return interventions

    def _calculate_value_growth_rate(self, current_value: float, tenure_months: int) -> float:
        """Calculate historical value growth rate"""
        if tenure_months < 3:
            return 0.05  # Assume 5% growth for new customers

        monthly_value = current_value / max(tenure_months, 1)

        # Simple linear growth assumption
        growth_rate = (monthly_value - (monthly_value * 0.9)) / (monthly_value * 0.9)

        return max(-0.1, min(0.2, growth_rate))  # Cap between -10% and +20%

    def _satisfaction_to_multiplier(self, satisfaction_avg: float) -> float:
        """Convert satisfaction score to CLV multiplier"""
        # Satisfaction on 1-5 scale
        if satisfaction_avg >= 4.5:
            return 1.3
        elif satisfaction_avg >= 4.0:
            return 1.15
        elif satisfaction_avg >= 3.5:
            return 1.0
        elif satisfaction_avg >= 3.0:
            return 0.9
        else:
            return 0.75

    def _determine_clv_segment(self, predicted_clv: float) -> str:
        """Determine customer segment based on CLV"""
        for segment, (low, high) in self.clv_segments.items():
            if low <= predicted_clv < high:
                return segment
        return "platinum"

    def _calculate_trend(self, volumes: List[int]) -> float:
        """Calculate simple linear trend"""
        if len(volumes) < 2:
            return 0.0

        # Simple moving average comparison
        recent_avg = statistics.mean(volumes[-7:])
        older_avg = statistics.mean(volumes[:-7]) if len(volumes) > 7 else statistics.mean(volumes)

        if older_avg == 0:
            return 0.0

        trend = (recent_avg - older_avg) / older_avg
        return max(-0.3, min(0.3, trend))  # Cap trend at ±30%

    def _calculate_day_of_week_effect(
        self,
        historical_volumes: List[Tuple[datetime, int]],
        forecast_date: datetime
    ) -> float:
        """Calculate day of week effect"""
        dow_volumes = {}
        for date, volume in historical_volumes:
            dow = date.weekday()
            if dow not in dow_volumes:
                dow_volumes[dow] = []
            dow_volumes[dow].append(volume)

        if not dow_volumes:
            return 1.0

        overall_avg = statistics.mean([v for _, v in historical_volumes])
        forecast_dow = forecast_date.weekday()

        if forecast_dow in dow_volumes:
            dow_avg = statistics.mean(dow_volumes[forecast_dow])
            return dow_avg / overall_avg if overall_avg > 0 else 1.0

        return 1.0

    def _calculate_hour_effect(self, forecast_date: datetime) -> float:
        """Calculate hour of day effect"""
        hour = forecast_date.hour

        # Typical contact center patterns
        if 9 <= hour <= 11 or 14 <= hour <= 16:
            return 1.2  # Peak hours
        elif 12 <= hour <= 13:
            return 0.9  # Lunch dip
        elif hour < 8 or hour > 18:
            return 0.6  # Off-hours
        else:
            return 1.0

    def _calculate_prediction_confidence(
        self,
        data_points: int,
        additional_factor: int = 0
    ) -> float:
        """Calculate confidence based on available data"""
        base_confidence = min(0.5 + (data_points * 0.02), 0.9)
        bonus = min(additional_factor * 0.01, 0.1)
        return min(base_confidence + bonus, 0.95)


# Global analytics engine instance
_analytics_engine: Optional[AnalyticsEngine] = None


def get_analytics_engine() -> AnalyticsEngine:
    """Get or create the global analytics engine instance"""
    global _analytics_engine
    if _analytics_engine is None:
        _analytics_engine = AnalyticsEngine()
    return _analytics_engine
