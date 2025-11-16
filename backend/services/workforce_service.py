"""
Workforce Management Service
AI-driven forecasting, scheduling optimization, and real-time adherence monitoring
"""

import os
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta, time
from enum import Enum
import logging
import statistics

logger = logging.getLogger(__name__)


class ShiftType(str, Enum):
    """Shift types"""
    MORNING = "morning"  # 8am-4pm
    AFTERNOON = "afternoon"  # 12pm-8pm
    EVENING = "evening"  # 4pm-12am
    NIGHT = "night"  # 12am-8am
    FLEXIBLE = "flexible"


class ScheduleStatus(str, Enum):
    """Schedule status"""
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


@dataclass
class StaffingRequirement:
    """Staffing requirement for a time period"""
    datetime_start: datetime
    datetime_end: datetime
    required_agents: int
    required_skills: List[str]
    priority: int  # 1-5
    confidence: float  # 0.0-1.0


@dataclass
class AgentSchedule:
    """Agent schedule entry"""
    agent_id: str
    shift_date: datetime
    shift_type: ShiftType
    start_time: datetime
    end_time: datetime
    break_times: List[Tuple[datetime, datetime]]
    assigned_skills: List[str]
    is_overtime: bool = False


@dataclass
class AdherenceMetrics:
    """Real-time adherence metrics"""
    agent_id: str
    scheduled_state: str
    actual_state: str
    adherence_percentage: float
    total_scheduled_time: int  # minutes
    total_adherent_time: int  # minutes
    exceptions: List[Dict]
    measured_at: datetime


@dataclass
class ScheduleOptimizationResult:
    """Result of schedule optimization"""
    schedule_id: str
    total_agents: int
    total_shifts: int
    coverage_score: float  # 0.0-1.0
    cost_efficiency: float  # 0.0-1.0
    agent_satisfaction_score: float  # 0.0-1.0
    schedules: List[AgentSchedule]
    optimization_metrics: Dict


class WorkforceManagementEngine:
    """
    Comprehensive workforce management with forecasting and optimization
    """

    # Standard shift times
    SHIFT_TEMPLATES = {
        ShiftType.MORNING: (time(8, 0), time(16, 0)),
        ShiftType.AFTERNOON: (time(12, 0), time(20, 0)),
        ShiftType.EVENING: (time(16, 0), time(0, 0)),
        ShiftType.NIGHT: (time(0, 0), time(8, 0))
    }

    # Standard break schedule (15min, 30min lunch, 15min)
    STANDARD_BREAKS = [
        (120, 15),  # 2 hours in, 15 min break
        (240, 30),  # 4 hours in, 30 min lunch
        (390, 15)   # 6.5 hours in, 15 min break
    ]

    def __init__(self):
        self.target_service_level = 0.90  # 90% of calls answered in 20 seconds
        self.target_occupancy = 0.85  # 85% agent occupancy
        self.shrinkage_factor = 0.30  # 30% for breaks, training, etc.

    def forecast_staffing_requirements(
        self,
        forecast_start: datetime,
        forecast_end: datetime,
        historical_volumes: List[Tuple[datetime, int]],
        average_handle_time: int = 300,  # seconds
        interval_minutes: int = 30
    ) -> List[StaffingRequirement]:
        """
        Forecast staffing requirements using Erlang C model
        """
        requirements = []
        current_time = forecast_start

        while current_time < forecast_end:
            interval_end = current_time + timedelta(minutes=interval_minutes)

            # Predict volume for this interval
            predicted_volume = self._predict_volume_for_interval(
                current_time,
                historical_volumes
            )

            # Calculate required agents using Erlang C
            required_agents = self._calculate_required_agents(
                predicted_volume,
                average_handle_time,
                interval_minutes * 60,  # convert to seconds
                self.target_service_level
            )

            # Adjust for shrinkage
            required_agents_with_shrinkage = int(required_agents / (1 - self.shrinkage_factor))

            requirements.append(
                StaffingRequirement(
                    datetime_start=current_time,
                    datetime_end=interval_end,
                    required_agents=required_agents_with_shrinkage,
                    required_skills=[],
                    priority=self._determine_interval_priority(current_time),
                    confidence=0.85
                )
            )

            current_time = interval_end

        return requirements

    def optimize_schedule(
        self,
        staffing_requirements: List[StaffingRequirement],
        available_agents: List[Dict],
        constraints: Optional[Dict] = None
    ) -> ScheduleOptimizationResult:
        """
        Optimize agent schedules to meet staffing requirements
        Uses greedy algorithm with constraint satisfaction
        """
        constraints = constraints or {}
        max_shifts_per_agent = constraints.get("max_shifts_per_week", 5)
        min_rest_hours = constraints.get("min_rest_hours", 12)

        schedules = []
        agent_shift_counts = {agent["id"]: 0 for agent in available_agents}
        agent_last_shift_end = {}

        # Group requirements by day
        requirements_by_day = self._group_requirements_by_day(staffing_requirements)

        for day, day_requirements in requirements_by_day.items():
            # Determine shift coverage needed
            shift_coverage = self._calculate_shift_coverage(day_requirements)

            # Assign agents to shifts
            for shift_type, count in shift_coverage.items():
                assigned_count = 0

                for agent in available_agents:
                    agent_id = agent["id"]

                    # Check constraints
                    if agent_shift_counts[agent_id] >= max_shifts_per_agent:
                        continue

                    # Check minimum rest period
                    if agent_id in agent_last_shift_end:
                        last_end = agent_last_shift_end[agent_id]
                        next_start = self._get_shift_start_time(day, shift_type)
                        hours_between = (next_start - last_end).total_seconds() / 3600

                        if hours_between < min_rest_hours:
                            continue

                    # Check skill match
                    if not self._agent_matches_requirements(agent, day_requirements):
                        continue

                    # Assign shift
                    schedule = self._create_agent_schedule(
                        agent_id,
                        day,
                        shift_type,
                        agent.get("skills", {})
                    )

                    schedules.append(schedule)
                    agent_shift_counts[agent_id] += 1
                    agent_last_shift_end[agent_id] = schedule.end_time
                    assigned_count += 1

                    if assigned_count >= count:
                        break

        # Calculate optimization metrics
        coverage_score = self._calculate_coverage_score(schedules, staffing_requirements)
        cost_efficiency = self._calculate_cost_efficiency(schedules, available_agents)
        satisfaction_score = self._calculate_satisfaction_score(agent_shift_counts, max_shifts_per_agent)

        return ScheduleOptimizationResult(
            schedule_id=f"schedule_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
            total_agents=len(set(s.agent_id for s in schedules)),
            total_shifts=len(schedules),
            coverage_score=coverage_score,
            cost_efficiency=cost_efficiency,
            agent_satisfaction_score=satisfaction_score,
            schedules=schedules,
            optimization_metrics={
                "average_shifts_per_agent": statistics.mean(agent_shift_counts.values()) if agent_shift_counts else 0,
                "total_hours_scheduled": sum((s.end_time - s.start_time).total_seconds() / 3600 for s in schedules),
                "overtime_shifts": sum(1 for s in schedules if s.is_overtime)
            }
        )

    def monitor_real_time_adherence(
        self,
        agent_id: str,
        current_schedule: AgentSchedule,
        actual_activities: List[Dict]
    ) -> AdherenceMetrics:
        """
        Monitor agent adherence to schedule in real-time
        """
        now = datetime.utcnow()

        # Calculate what agent should be doing
        scheduled_state = self._get_scheduled_state(current_schedule, now)

        # Get current actual state
        actual_state = actual_activities[-1]["state"] if actual_activities else "unknown"

        # Calculate adherence percentage
        total_scheduled = 0
        total_adherent = 0
        exceptions = []

        for activity in actual_activities:
            activity_start = activity["start_time"]
            activity_end = activity.get("end_time", now)
            activity_duration = (activity_end - activity_start).total_seconds() / 60

            expected_state = self._get_scheduled_state(current_schedule, activity_start)

            total_scheduled += activity_duration

            if activity["state"] == expected_state:
                total_adherent += activity_duration
            else:
                exceptions.append({
                    "start_time": activity_start.isoformat(),
                    "duration_minutes": activity_duration,
                    "expected": expected_state,
                    "actual": activity["state"],
                    "reason": activity.get("reason", "unknown")
                })

        adherence_percentage = (total_adherent / total_scheduled * 100) if total_scheduled > 0 else 100.0

        return AdherenceMetrics(
            agent_id=agent_id,
            scheduled_state=scheduled_state,
            actual_state=actual_state,
            adherence_percentage=round(adherence_percentage, 2),
            total_scheduled_time=int(total_scheduled),
            total_adherent_time=int(total_adherent),
            exceptions=exceptions,
            measured_at=now
        )

    def recommend_schedule_adjustments(
        self,
        current_schedule: ScheduleOptimizationResult,
        actual_volumes: List[Tuple[datetime, int]],
        adherence_data: List[AdherenceMetrics]
    ) -> List[Dict]:
        """
        Recommend real-time schedule adjustments based on actual conditions
        """
        recommendations = []

        # Check if current staffing is sufficient
        current_hour = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
        current_volume = self._get_volume_for_hour(actual_volumes, current_hour)

        scheduled_agents = len([
            s for s in current_schedule.schedules
            if s.start_time <= datetime.utcnow() <= s.end_time
        ])

        # Calculate if we need more or fewer agents
        optimal_agents = self._calculate_required_agents(
            current_volume,
            300,  # average handle time
            3600,  # 1 hour interval
            self.target_service_level
        )

        if scheduled_agents < optimal_agents * 0.9:
            shortage = int(optimal_agents - scheduled_agents)
            recommendations.append({
                "type": "understaffed",
                "severity": "high" if shortage > 2 else "medium",
                "description": f"Current staffing is {shortage} agents below optimal",
                "action": "Request voluntary overtime or call backup agents",
                "expected_impact": f"Improve service level by {shortage * 5}%"
            })

        elif scheduled_agents > optimal_agents * 1.2:
            overstaffed = int(scheduled_agents - optimal_agents)
            recommendations.append({
                "type": "overstaffed",
                "severity": "low",
                "description": f"Current staffing is {overstaffed} agents above optimal",
                "action": "Offer voluntary time off or assign to training",
                "expected_impact": f"Reduce labor costs by ${overstaffed * 25}/hour"
            })

        # Check adherence issues
        low_adherence_agents = [
            a for a in adherence_data
            if a.adherence_percentage < 85
        ]

        if len(low_adherence_agents) > 3:
            recommendations.append({
                "type": "adherence_issue",
                "severity": "medium",
                "description": f"{len(low_adherence_agents)} agents have low adherence (<85%)",
                "action": "Review and address adherence exceptions with team leads",
                "expected_impact": "Improve overall adherence by 10%"
            })

        return recommendations

    # Private helper methods

    def _predict_volume_for_interval(
        self,
        target_time: datetime,
        historical_volumes: List[Tuple[datetime, int]]
    ) -> int:
        """Predict interaction volume for specific interval"""
        if not historical_volumes:
            return 10  # Default baseline

        # Find similar time periods from history
        target_hour = target_time.hour
        target_dow = target_time.weekday()

        similar_periods = [
            volume for dt, volume in historical_volumes
            if dt.hour == target_hour and dt.weekday() == target_dow
        ]

        if similar_periods:
            return int(statistics.mean(similar_periods))

        # Fallback to hour average
        hour_periods = [
            volume for dt, volume in historical_volumes
            if dt.hour == target_hour
        ]

        return int(statistics.mean(hour_periods)) if hour_periods else 10

    def _calculate_required_agents(
        self,
        calls_per_interval: int,
        average_handle_time: int,
        interval_seconds: int,
        target_service_level: float
    ) -> int:
        """
        Calculate required agents using simplified Erlang C approximation
        """
        if calls_per_interval == 0:
            return 1

        # Calculate traffic intensity (Erlangs)
        traffic_intensity = (calls_per_interval * average_handle_time) / interval_seconds

        # Simplified staffing calculation
        # For 80% service level: agents ≈ traffic + sqrt(traffic) * 2
        # For 90% service level: agents ≈ traffic + sqrt(traffic) * 2.5

        import math
        multiplier = 2.5 if target_service_level >= 0.90 else 2.0

        required_agents = traffic_intensity + (math.sqrt(traffic_intensity) * multiplier)

        return max(1, int(math.ceil(required_agents)))

    def _determine_interval_priority(self, interval_time: datetime) -> int:
        """Determine priority of time interval (1-5)"""
        hour = interval_time.hour

        # Peak hours (9am-5pm) = high priority
        if 9 <= hour < 17:
            return 4

        # Shoulder hours (8am, 5-7pm) = medium priority
        if hour == 8 or 17 <= hour < 19:
            return 3

        # Evening (7pm-10pm) = normal priority
        if 19 <= hour < 22:
            return 2

        # Night/early morning = low priority
        return 1

    def _group_requirements_by_day(
        self,
        requirements: List[StaffingRequirement]
    ) -> Dict[datetime, List[StaffingRequirement]]:
        """Group staffing requirements by day"""
        by_day = {}

        for req in requirements:
            day = req.datetime_start.date()
            if day not in by_day:
                by_day[day] = []
            by_day[day].append(req)

        return by_day

    def _calculate_shift_coverage(
        self,
        day_requirements: List[StaffingRequirement]
    ) -> Dict[ShiftType, int]:
        """Calculate how many shifts of each type are needed"""
        shift_needs = {
            ShiftType.MORNING: 0,
            ShiftType.AFTERNOON: 0,
            ShiftType.EVENING: 0,
            ShiftType.NIGHT: 0
        }

        for req in day_requirements:
            hour = req.datetime_start.hour

            # Classify into shift type
            if 8 <= hour < 12:
                shift_needs[ShiftType.MORNING] = max(shift_needs[ShiftType.MORNING], req.required_agents)
            elif 12 <= hour < 16:
                shift_needs[ShiftType.AFTERNOON] = max(shift_needs[ShiftType.AFTERNOON], req.required_agents)
            elif 16 <= hour < 24:
                shift_needs[ShiftType.EVENING] = max(shift_needs[ShiftType.EVENING], req.required_agents)
            else:
                shift_needs[ShiftType.NIGHT] = max(shift_needs[ShiftType.NIGHT], req.required_agents)

        return shift_needs

    def _get_shift_start_time(self, day: datetime, shift_type: ShiftType) -> datetime:
        """Get shift start datetime"""
        start_time, _ = self.SHIFT_TEMPLATES[shift_type]
        return datetime.combine(day, start_time)

    def _agent_matches_requirements(
        self,
        agent: Dict,
        requirements: List[StaffingRequirement]
    ) -> bool:
        """Check if agent skills match requirements"""
        agent_skills = set(agent.get("skills", {}).get("technical_skills", []))

        for req in requirements:
            required_skills = set(req.required_skills)
            if required_skills and not agent_skills.intersection(required_skills):
                return False

        return True

    def _create_agent_schedule(
        self,
        agent_id: str,
        shift_date: datetime,
        shift_type: ShiftType,
        agent_skills: Dict
    ) -> AgentSchedule:
        """Create agent schedule entry with breaks"""
        start_time_obj, end_time_obj = self.SHIFT_TEMPLATES[shift_type]

        start_time = datetime.combine(shift_date, start_time_obj)
        end_time = datetime.combine(shift_date, end_time_obj)

        # Handle overnight shifts
        if end_time_obj < start_time_obj:
            end_time += timedelta(days=1)

        # Calculate break times
        breaks = []
        for minutes_in, duration in self.STANDARD_BREAKS:
            break_start = start_time + timedelta(minutes=minutes_in)
            break_end = break_start + timedelta(minutes=duration)
            if break_end <= end_time:
                breaks.append((break_start, break_end))

        return AgentSchedule(
            agent_id=agent_id,
            shift_date=shift_date,
            shift_type=shift_type,
            start_time=start_time,
            end_time=end_time,
            break_times=breaks,
            assigned_skills=agent_skills.get("technical_skills", []),
            is_overtime=False
        )

    def _calculate_coverage_score(
        self,
        schedules: List[AgentSchedule],
        requirements: List[StaffingRequirement]
    ) -> float:
        """Calculate how well schedule covers requirements"""
        if not requirements:
            return 1.0

        total_coverage = 0
        for req in requirements:
            # Count agents working during this requirement
            agents_working = len([
                s for s in schedules
                if s.start_time <= req.datetime_start < s.end_time
            ])

            coverage_ratio = min(1.0, agents_working / req.required_agents)
            total_coverage += coverage_ratio

        return total_coverage / len(requirements)

    def _calculate_cost_efficiency(
        self,
        schedules: List[AgentSchedule],
        available_agents: List[Dict]
    ) -> float:
        """Calculate cost efficiency of schedule"""
        # Simple metric: fewer total hours = better efficiency
        total_hours = sum((s.end_time - s.start_time).total_seconds() / 3600 for s in schedules)
        optimal_hours = len(set(s.agent_id for s in schedules)) * 40  # 40 hour work week

        if total_hours <= optimal_hours:
            return 1.0

        # Penalize overtime
        return optimal_hours / total_hours

    def _calculate_satisfaction_score(
        self,
        agent_shift_counts: Dict[str, int],
        max_shifts: int
    ) -> float:
        """Calculate agent satisfaction score based on shift distribution"""
        if not agent_shift_counts:
            return 1.0

        counts = list(agent_shift_counts.values())
        avg_shifts = statistics.mean(counts)

        # Ideal is balanced distribution
        variance = statistics.variance(counts) if len(counts) > 1 else 0

        # Lower variance = higher satisfaction
        satisfaction = 1.0 - min(variance / (max_shifts ** 2), 0.5)

        return satisfaction

    def _get_scheduled_state(self, schedule: AgentSchedule, check_time: datetime) -> str:
        """Get what agent should be doing at specific time"""
        if not (schedule.start_time <= check_time < schedule.end_time):
            return "off_shift"

        # Check if in break
        for break_start, break_end in schedule.break_times:
            if break_start <= check_time < break_end:
                duration = (break_end - break_start).total_seconds() / 60
                if duration >= 30:
                    return "lunch"
                else:
                    return "break"

        return "available"

    def _get_volume_for_hour(
        self,
        volumes: List[Tuple[datetime, int]],
        target_hour: datetime
    ) -> int:
        """Get volume for specific hour"""
        matching = [v for dt, v in volumes if dt.replace(minute=0, second=0) == target_hour]
        return matching[0] if matching else 10


# Global workforce management engine
_workforce_engine: Optional[WorkforceManagementEngine] = None


def get_workforce_engine() -> WorkforceManagementEngine:
    """Get or create the global workforce management engine"""
    global _workforce_engine
    if _workforce_engine is None:
        _workforce_engine = WorkforceManagementEngine()
    return _workforce_engine
