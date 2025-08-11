import json
import os
from typing import Dict, Any, Optional
from datetime import datetime
import asyncio
from pathlib import Path

class JSONStorage:
    """Utility class for managing JSON file storage for document data and analytics"""
    
    def __init__(self, base_path: str = "./data"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(exist_ok=True)
        
        # Create subdirectories for different data types
        (self.base_path / "customers").mkdir(exist_ok=True)
        (self.base_path / "interactions").mkdir(exist_ok=True)
        (self.base_path / "analytics").mkdir(exist_ok=True)
        (self.base_path / "context").mkdir(exist_ok=True)
    
    async def save_json(self, category: str, filename: str, data: dict) -> bool:
        """Save data to JSON file in specified category"""
        try:
            category_path = self.base_path / category
            category_path.mkdir(exist_ok=True)
            
            filepath = category_path / f"{filename}.json"
            
            # Add timestamp to data
            data_with_timestamp = {
                **data,
                "last_updated": datetime.utcnow().isoformat()
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data_with_timestamp, f, indent=2, default=str, ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"Error saving JSON file {category}/{filename}: {e}")
            return False
    
    async def load_json(self, category: str, filename: str) -> Optional[dict]:
        """Load data from JSON file in specified category"""
        try:
            filepath = self.base_path / category / f"{filename}.json"
            
            if not filepath.exists():
                return None
            
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading JSON file {category}/{filename}: {e}")
            return None
    
    async def list_files(self, category: str) -> list:
        """List all JSON files in a category"""
        try:
            category_path = self.base_path / category
            if not category_path.exists():
                return []
            
            return [f.stem for f in category_path.glob("*.json")]
        except Exception as e:
            print(f"Error listing files in category {category}: {e}")
            return []
    
    async def delete_json(self, category: str, filename: str) -> bool:
        """Delete JSON file from specified category"""
        try:
            filepath = self.base_path / category / f"{filename}.json"
            
            if filepath.exists():
                filepath.unlink()
                return True
            return False
        except Exception as e:
            print(f"Error deleting JSON file {category}/{filename}: {e}")
            return False
    
    async def save_analytics_data(self, metric_name: str, data: dict) -> bool:
        """Save analytics data with date-based organization"""
        try:
            today = datetime.utcnow().strftime("%Y-%m-%d")
            filename = f"{metric_name}_{today}"
            return await self.save_json("analytics", filename, data)
        except Exception as e:
            print(f"Error saving analytics data {metric_name}: {e}")
            return False
    
    async def get_analytics_data(self, metric_name: str, date: str = None) -> Optional[dict]:
        """Get analytics data for specific metric and date"""
        try:
            if date is None:
                date = datetime.utcnow().strftime("%Y-%m-%d")
            
            filename = f"{metric_name}_{date}"
            return await self.load_json("analytics", filename)
        except Exception as e:
            print(f"Error getting analytics data {metric_name}: {e}")
            return None

# Global instance
json_storage = JSONStorage()

# In-memory cache for session management and real-time data
class MemoryCache:
    """In-memory cache for fast access to session and real-time data"""
    
    def __init__(self):
        self.cache: Dict[str, Any] = {}
        self.session_cache: Dict[str, Any] = {}
        self.agent_status_cache: Dict[str, Any] = {}
    
    def set(self, key: str, value: Any, category: str = "general") -> None:
        """Set value in cache"""
        if category == "session":
            self.session_cache[key] = value
        elif category == "agent_status":
            self.agent_status_cache[key] = value
        else:
            self.cache[key] = value
    
    def get(self, key: str, category: str = "general") -> Any:
        """Get value from cache"""
        if category == "session":
            return self.session_cache.get(key)
        elif category == "agent_status":
            return self.agent_status_cache.get(key)
        else:
            return self.cache.get(key)
    
    def delete(self, key: str, category: str = "general") -> bool:
        """Delete value from cache"""
        try:
            if category == "session":
                if key in self.session_cache:
                    del self.session_cache[key]
                    return True
            elif category == "agent_status":
                if key in self.agent_status_cache:
                    del self.agent_status_cache[key]
                    return True
            else:
                if key in self.cache:
                    del self.cache[key]
                    return True
            return False
        except Exception:
            return False
    
    def clear_category(self, category: str = "general") -> None:
        """Clear all values in a category"""
        if category == "session":
            self.session_cache.clear()
        elif category == "agent_status":
            self.agent_status_cache.clear()
        else:
            self.cache.clear()

# Global cache instance
memory_cache = MemoryCache()

class InteractionAnalyticsStorage:
    """Specialized storage for interaction analytics and time-series data"""
    
    def __init__(self, json_storage: JSONStorage):
        self.json_storage = json_storage
        self.analytics_path = self.json_storage.base_path / "analytics" / "interactions"
        self.analytics_path.mkdir(exist_ok=True)
        
        # Create subdirectories for different time periods
        (self.analytics_path / "daily").mkdir(exist_ok=True)
        (self.analytics_path / "hourly").mkdir(exist_ok=True)
        (self.analytics_path / "monthly").mkdir(exist_ok=True)
    
    async def save_interaction_metrics(self, interaction_id: str, metrics: dict) -> bool:
        """Save interaction metrics with timestamp"""
        try:
            timestamp = datetime.utcnow()
            date_str = timestamp.strftime("%Y-%m-%d")
            hour_str = timestamp.strftime("%Y-%m-%d_%H")
            month_str = timestamp.strftime("%Y-%m")
            
            # Prepare metrics data
            metrics_data = {
                "interaction_id": interaction_id,
                "timestamp": timestamp.isoformat(),
                "metrics": metrics
            }
            
            # Save to daily aggregation
            daily_file = self.analytics_path / "daily" / f"interactions_{date_str}.json"
            await self._append_to_analytics_file(daily_file, metrics_data)
            
            # Save to hourly aggregation
            hourly_file = self.analytics_path / "hourly" / f"interactions_{hour_str}.json"
            await self._append_to_analytics_file(hourly_file, metrics_data)
            
            # Save to monthly aggregation
            monthly_file = self.analytics_path / "monthly" / f"interactions_{month_str}.json"
            await self._append_to_analytics_file(monthly_file, metrics_data)
            
            return True
        except Exception as e:
            print(f"Error saving interaction metrics for {interaction_id}: {e}")
            return False
    
    async def _append_to_analytics_file(self, filepath: Path, data: dict) -> None:
        """Append data to analytics file"""
        try:
            if filepath.exists():
                with open(filepath, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
            else:
                existing_data = {"interactions": [], "summary": {}}
            
            existing_data["interactions"].append(data)
            existing_data["last_updated"] = datetime.utcnow().isoformat()
            
            # Update summary statistics
            if "summary" not in existing_data:
                existing_data["summary"] = {}
            
            existing_data["summary"]["total_interactions"] = len(existing_data["interactions"])
            existing_data["summary"]["date_range"] = {
                "start": existing_data["interactions"][0]["timestamp"] if existing_data["interactions"] else None,
                "end": existing_data["interactions"][-1]["timestamp"] if existing_data["interactions"] else None
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(existing_data, f, indent=2, default=str, ensure_ascii=False)
        
        except Exception as e:
            print(f"Error appending to analytics file {filepath}: {e}")
    
    async def get_interaction_analytics(self, period: str = "daily", date: str = None) -> Optional[dict]:
        """Get interaction analytics for specified period"""
        try:
            if date is None:
                if period == "daily":
                    date = datetime.utcnow().strftime("%Y-%m-%d")
                elif period == "hourly":
                    date = datetime.utcnow().strftime("%Y-%m-%d_%H")
                elif period == "monthly":
                    date = datetime.utcnow().strftime("%Y-%m")
            
            filepath = self.analytics_path / period / f"interactions_{date}.json"
            
            if not filepath.exists():
                return None
            
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        except Exception as e:
            print(f"Error getting interaction analytics for {period}/{date}: {e}")
            return None
    
    async def save_sentiment_timeline(self, interaction_id: str, sentiment_data: list) -> bool:
        """Save sentiment analysis timeline for an interaction"""
        try:
            sentiment_timeline = {
                "interaction_id": interaction_id,
                "timeline": sentiment_data,
                "created_at": datetime.utcnow().isoformat()
            }
            
            return await self.json_storage.save_json(
                "interactions", 
                f"{interaction_id}_sentiment_timeline", 
                sentiment_timeline
            )
        except Exception as e:
            print(f"Error saving sentiment timeline for {interaction_id}: {e}")
            return False
    
    async def get_sentiment_timeline(self, interaction_id: str) -> Optional[dict]:
        """Get sentiment timeline for an interaction"""
        try:
            return await self.json_storage.load_json(
                "interactions", 
                f"{interaction_id}_sentiment_timeline"
            )
        except Exception as e:
            print(f"Error getting sentiment timeline for {interaction_id}: {e}")
            return None
    
    async def save_transcript_analytics(self, interaction_id: str, transcript_data: dict) -> bool:
        """Save transcript analytics including word frequency, topics, etc."""
        try:
            analytics_data = {
                "interaction_id": interaction_id,
                "word_frequency": transcript_data.get("word_frequency", {}),
                "key_topics": transcript_data.get("key_topics", []),
                "conversation_flow": transcript_data.get("conversation_flow", []),
                "pii_detected": transcript_data.get("pii_detected", []),
                "compliance_flags": transcript_data.get("compliance_flags", []),
                "created_at": datetime.utcnow().isoformat()
            }
            
            return await self.json_storage.save_json(
                "interactions", 
                f"{interaction_id}_transcript_analytics", 
                analytics_data
            )
        except Exception as e:
            print(f"Error saving transcript analytics for {interaction_id}: {e}")
            return False
    
    async def aggregate_daily_metrics(self, date: str = None) -> dict:
        """Aggregate daily interaction metrics"""
        try:
            if date is None:
                date = datetime.utcnow().strftime("%Y-%m-%d")
            
            daily_data = await self.get_interaction_analytics("daily", date)
            if not daily_data:
                return {}
            
            interactions = daily_data.get("interactions", [])
            
            # Calculate aggregated metrics
            total_interactions = len(interactions)
            channels = {}
            sentiment_scores = []
            resolution_rates = []
            
            for interaction in interactions:
                metrics = interaction.get("metrics", {})
                
                # Channel distribution
                channel = metrics.get("channel", "unknown")
                channels[channel] = channels.get(channel, 0) + 1
                
                # Sentiment scores
                if "sentiment_score" in metrics:
                    sentiment_scores.append(metrics["sentiment_score"])
                
                # Resolution rates
                if "is_resolved" in metrics:
                    resolution_rates.append(1 if metrics["is_resolved"] else 0)
            
            aggregated = {
                "date": date,
                "total_interactions": total_interactions,
                "channel_distribution": channels,
                "average_sentiment": sum(sentiment_scores) / len(sentiment_scores) if sentiment_scores else 0,
                "resolution_rate": sum(resolution_rates) / len(resolution_rates) if resolution_rates else 0,
                "generated_at": datetime.utcnow().isoformat()
            }
            
            # Save aggregated metrics
            await self.json_storage.save_json("analytics", f"daily_summary_{date}", aggregated)
            
            return aggregated
        
        except Exception as e:
            print(f"Error aggregating daily metrics for {date}: {e}")
            return {}

# Global interaction analytics storage instance
interaction_analytics = InteractionAnalyticsStorage(json_storage)

class RealTimeInteractionCache:
    """Real-time cache for active interactions and live updates"""
    
    def __init__(self, memory_cache: MemoryCache):
        self.memory_cache = memory_cache
        self.active_interactions = {}
        self.interaction_queues = {}
    
    def start_interaction(self, interaction_id: str, interaction_data: dict) -> None:
        """Start tracking a new interaction"""
        self.active_interactions[interaction_id] = {
            **interaction_data,
            "start_time": datetime.utcnow().isoformat(),
            "last_update": datetime.utcnow().isoformat(),
            "transcript_segments": [],
            "sentiment_history": [],
            "ai_suggestions": []
        }
        
        # Cache in memory for fast access
        self.memory_cache.set(f"interaction_{interaction_id}", self.active_interactions[interaction_id])
    
    def update_interaction(self, interaction_id: str, update_data: dict) -> bool:
        """Update an active interaction"""
        try:
            if interaction_id in self.active_interactions:
                self.active_interactions[interaction_id].update(update_data)
                self.active_interactions[interaction_id]["last_update"] = datetime.utcnow().isoformat()
                
                # Update memory cache
                self.memory_cache.set(f"interaction_{interaction_id}", self.active_interactions[interaction_id])
                return True
            return False
        except Exception as e:
            print(f"Error updating interaction {interaction_id}: {e}")
            return False
    
    def add_transcript_segment(self, interaction_id: str, segment: dict) -> bool:
        """Add a transcript segment to an active interaction"""
        try:
            if interaction_id in self.active_interactions:
                self.active_interactions[interaction_id]["transcript_segments"].append({
                    **segment,
                    "timestamp": datetime.utcnow().isoformat()
                })
                
                # Update memory cache
                self.memory_cache.set(f"interaction_{interaction_id}", self.active_interactions[interaction_id])
                return True
            return False
        except Exception as e:
            print(f"Error adding transcript segment to {interaction_id}: {e}")
            return False
    
    def add_sentiment_update(self, interaction_id: str, sentiment: dict) -> bool:
        """Add sentiment analysis update to an active interaction"""
        try:
            if interaction_id in self.active_interactions:
                self.active_interactions[interaction_id]["sentiment_history"].append({
                    **sentiment,
                    "timestamp": datetime.utcnow().isoformat()
                })
                
                # Update memory cache
                self.memory_cache.set(f"interaction_{interaction_id}", self.active_interactions[interaction_id])
                return True
            return False
        except Exception as e:
            print(f"Error adding sentiment update to {interaction_id}: {e}")
            return False
    
    def end_interaction(self, interaction_id: str) -> Optional[dict]:
        """End an interaction and return final data"""
        try:
            if interaction_id in self.active_interactions:
                final_data = self.active_interactions[interaction_id]
                final_data["end_time"] = datetime.utcnow().isoformat()
                
                # Remove from active tracking
                del self.active_interactions[interaction_id]
                self.memory_cache.delete(f"interaction_{interaction_id}")
                
                return final_data
            return None
        except Exception as e:
            print(f"Error ending interaction {interaction_id}: {e}")
            return None
    
    def get_active_interaction(self, interaction_id: str) -> Optional[dict]:
        """Get data for an active interaction"""
        return self.active_interactions.get(interaction_id)
    
    def get_all_active_interactions(self) -> dict:
        """Get all active interactions"""
        return self.active_interactions.copy()

# Global real-time interaction cache instance
realtime_interactions = RealTimeInteractionCache(memory_cache)

class AgentStatusCache:
    """Real-time cache for agent status and availability management"""
    
    def __init__(self, memory_cache: MemoryCache):
        self.memory_cache = memory_cache
        self.agent_status = {}
        self.agent_queues = {}
        self.skill_matrix = {}
        self.emotional_compatibility_cache = {}
    
    def update_agent_status(self, agent_id: str, status: str, additional_data: dict = None) -> bool:
        """Update agent status in real-time"""
        try:
            status_data = {
                "agent_id": agent_id,
                "status": status,
                "last_updated": datetime.utcnow().isoformat(),
                "additional_data": additional_data or {}
            }
            
            self.agent_status[agent_id] = status_data
            self.memory_cache.set(f"agent_status_{agent_id}", status_data, "agent_status")
            
            return True
        except Exception as e:
            print(f"Error updating agent status for {agent_id}: {e}")
            return False
    
    def get_agent_status(self, agent_id: str) -> Optional[dict]:
        """Get current agent status"""
        return self.agent_status.get(agent_id)
    
    def get_available_agents(self, required_skills: list = None, channel: str = None) -> list:
        """Get list of available agents, optionally filtered by skills and channel"""
        available_agents = []
        
        for agent_id, status_data in self.agent_status.items():
            if status_data["status"] == "available":
                agent_data = {
                    "agent_id": agent_id,
                    "status": status_data["status"],
                    "last_updated": status_data["last_updated"]
                }
                
                # Check skill requirements
                if required_skills:
                    agent_skills = self.skill_matrix.get(agent_id, {})
                    if not all(skill in agent_skills for skill in required_skills):
                        continue
                
                # Check channel compatibility
                if channel:
                    agent_channels = status_data.get("additional_data", {}).get("preferred_channels", [])
                    if channel not in agent_channels and agent_channels:  # If agent has preferences, check them
                        continue
                
                available_agents.append(agent_data)
        
        return available_agents
    
    def update_agent_skills(self, agent_id: str, skills: dict) -> bool:
        """Update agent skill matrix"""
        try:
            self.skill_matrix[agent_id] = skills
            self.memory_cache.set(f"agent_skills_{agent_id}", skills, "agent_status")
            return True
        except Exception as e:
            print(f"Error updating agent skills for {agent_id}: {e}")
            return False
    
    def get_agent_skills(self, agent_id: str) -> dict:
        """Get agent skills"""
        return self.skill_matrix.get(agent_id, {})
    
    def update_emotional_compatibility(self, agent_id: str, compatibility_profile: dict) -> bool:
        """Update agent emotional compatibility profile"""
        try:
            self.emotional_compatibility_cache[agent_id] = compatibility_profile
            self.memory_cache.set(f"agent_emotional_{agent_id}", compatibility_profile, "agent_status")
            return True
        except Exception as e:
            print(f"Error updating emotional compatibility for {agent_id}: {e}")
            return False
    
    def get_emotional_compatibility(self, agent_id: str) -> dict:
        """Get agent emotional compatibility profile"""
        return self.emotional_compatibility_cache.get(agent_id, {})
    
    def assign_interaction(self, agent_id: str, interaction_id: str) -> bool:
        """Assign an interaction to an agent"""
        try:
            if agent_id not in self.agent_queues:
                self.agent_queues[agent_id] = []
            
            self.agent_queues[agent_id].append({
                "interaction_id": interaction_id,
                "assigned_at": datetime.utcnow().isoformat()
            })
            
            # Update agent status to busy if this is their first interaction
            if len(self.agent_queues[agent_id]) == 1:
                self.update_agent_status(agent_id, "busy")
            
            return True
        except Exception as e:
            print(f"Error assigning interaction {interaction_id} to agent {agent_id}: {e}")
            return False
    
    def complete_interaction(self, agent_id: str, interaction_id: str) -> bool:
        """Mark an interaction as completed for an agent"""
        try:
            if agent_id in self.agent_queues:
                self.agent_queues[agent_id] = [
                    item for item in self.agent_queues[agent_id] 
                    if item["interaction_id"] != interaction_id
                ]
                
                # Update agent status to available if no more interactions
                if len(self.agent_queues[agent_id]) == 0:
                    self.update_agent_status(agent_id, "available")
                
                return True
            return False
        except Exception as e:
            print(f"Error completing interaction {interaction_id} for agent {agent_id}: {e}")
            return False
    
    def get_agent_workload(self, agent_id: str) -> dict:
        """Get current workload for an agent"""
        queue = self.agent_queues.get(agent_id, [])
        return {
            "agent_id": agent_id,
            "current_interactions": len(queue),
            "interactions": queue,
            "status": self.agent_status.get(agent_id, {}).get("status", "unknown")
        }
    
    def get_all_agent_statuses(self) -> dict:
        """Get status of all agents"""
        return self.agent_status.copy()

class RoutingEngine:
    """Intelligent routing engine for agent-customer matching"""
    
    def __init__(self, agent_cache: AgentStatusCache):
        self.agent_cache = agent_cache
        self.routing_history = {}
        self.performance_metrics = {}
    
    def calculate_compatibility_score(self, customer_profile: dict, agent_profile: dict) -> float:
        """Calculate compatibility score between customer and agent"""
        try:
            score = 0.0
            factors = 0
            
            # Emotional compatibility (40% weight)
            customer_emotional_state = customer_profile.get("emotional_state", "neutral")
            agent_patience = agent_profile.get("patience_level", 0.5)
            agent_empathy = agent_profile.get("empathy_score", 0.5)
            
            if customer_emotional_state in ["frustrated", "angry"]:
                score += (agent_patience * 0.6 + agent_empathy * 0.4) * 0.4
            elif customer_emotional_state == "confused":
                score += (agent_patience * 0.4 + agent_empathy * 0.6) * 0.4
            else:
                score += (agent_patience * 0.5 + agent_empathy * 0.5) * 0.4
            
            factors += 0.4
            
            # Skill matching (30% weight)
            required_skills = customer_profile.get("required_skills", [])
            agent_skills = agent_profile.get("skills", {})
            
            if required_skills:
                skill_match_score = 0
                for skill in required_skills:
                    if skill in agent_skills:
                        skill_match_score += agent_skills[skill]
                skill_match_score = skill_match_score / len(required_skills)
                score += skill_match_score * 0.3
            else:
                score += 0.3  # No specific skills required
            
            factors += 0.3
            
            # Language compatibility (20% weight)
            customer_language = customer_profile.get("preferred_language", "en")
            agent_languages = agent_profile.get("language_skills", ["en"])
            
            if customer_language in agent_languages:
                score += 0.2
            else:
                score += 0.1  # Partial credit for multilingual agents
            
            factors += 0.2
            
            # Performance history (10% weight)
            agent_id = agent_profile.get("agent_id")
            if agent_id in self.performance_metrics:
                performance = self.performance_metrics[agent_id]
                avg_satisfaction = performance.get("customer_satisfaction_avg", 3.0) / 5.0
                resolution_rate = performance.get("first_call_resolution_rate", 0.5)
                performance_score = (avg_satisfaction * 0.6 + resolution_rate * 0.4)
                score += performance_score * 0.1
            else:
                score += 0.05  # Default score for new agents
            
            factors += 0.1
            
            return min(score / factors if factors > 0 else 0.0, 1.0)
        
        except Exception as e:
            print(f"Error calculating compatibility score: {e}")
            return 0.0
    
    def find_best_agent(self, customer_profile: dict, interaction_details: dict) -> Optional[dict]:
        """Find the best available agent for a customer"""
        try:
            # Get required skills from interaction
            required_skills = interaction_details.get("required_skills", [])
            channel = interaction_details.get("channel")
            priority = interaction_details.get("priority", 3)
            
            # Get available agents
            available_agents = self.agent_cache.get_available_agents(required_skills, channel)
            
            if not available_agents:
                return None
            
            # Calculate compatibility scores for each agent
            agent_scores = []
            for agent_data in available_agents:
                agent_id = agent_data["agent_id"]
                
                # Get detailed agent profile
                agent_skills = self.agent_cache.get_agent_skills(agent_id)
                emotional_profile = self.agent_cache.get_emotional_compatibility(agent_id)
                
                agent_profile = {
                    "agent_id": agent_id,
                    "skills": agent_skills,
                    **emotional_profile
                }
                
                compatibility_score = self.calculate_compatibility_score(customer_profile, agent_profile)
                
                # Adjust score based on current workload
                workload = self.agent_cache.get_agent_workload(agent_id)
                workload_penalty = workload["current_interactions"] * 0.1
                adjusted_score = max(0.0, compatibility_score - workload_penalty)
                
                agent_scores.append({
                    "agent_id": agent_id,
                    "compatibility_score": compatibility_score,
                    "adjusted_score": adjusted_score,
                    "current_workload": workload["current_interactions"]
                })
            
            # Sort by adjusted score (highest first)
            agent_scores.sort(key=lambda x: x["adjusted_score"], reverse=True)
            
            # For high priority interactions, prefer agents with lower workload
            if priority >= 4:
                agent_scores.sort(key=lambda x: (x["adjusted_score"], -x["current_workload"]), reverse=True)
            
            return agent_scores[0] if agent_scores else None
        
        except Exception as e:
            print(f"Error finding best agent: {e}")
            return None
    
    def route_interaction(self, customer_profile: dict, interaction_details: dict) -> dict:
        """Route an interaction to the best available agent"""
        try:
            interaction_id = interaction_details.get("interaction_id")
            
            # Find best agent
            best_agent = self.find_best_agent(customer_profile, interaction_details)
            
            if not best_agent:
                return {
                    "success": False,
                    "reason": "No available agents",
                    "estimated_wait_time": self.estimate_wait_time(interaction_details)
                }
            
            agent_id = best_agent["agent_id"]
            
            # Assign interaction to agent
            assignment_success = self.agent_cache.assign_interaction(agent_id, interaction_id)
            
            if assignment_success:
                # Record routing decision
                self.routing_history[interaction_id] = {
                    "agent_id": agent_id,
                    "customer_profile": customer_profile,
                    "compatibility_score": best_agent["compatibility_score"],
                    "routed_at": datetime.utcnow().isoformat(),
                    "routing_reason": "best_match"
                }
                
                return {
                    "success": True,
                    "agent_id": agent_id,
                    "compatibility_score": best_agent["compatibility_score"],
                    "estimated_wait_time": 0
                }
            else:
                return {
                    "success": False,
                    "reason": "Failed to assign interaction",
                    "estimated_wait_time": self.estimate_wait_time(interaction_details)
                }
        
        except Exception as e:
            print(f"Error routing interaction: {e}")
            return {
                "success": False,
                "reason": f"Routing error: {str(e)}",
                "estimated_wait_time": 300  # Default 5 minutes
            }
    
    def estimate_wait_time(self, interaction_details: dict) -> int:
        """Estimate wait time in seconds for an interaction"""
        try:
            channel = interaction_details.get("channel", "voice")
            priority = interaction_details.get("priority", 3)
            
            # Base wait times by channel (in seconds)
            base_wait_times = {
                "voice": 120,
                "chat": 60,
                "email": 300,
                "sms": 90,
                "social": 180
            }
            
            base_wait = base_wait_times.get(channel, 120)
            
            # Adjust for priority (higher priority = lower wait time)
            priority_multiplier = {
                5: 0.2,  # Urgent
                4: 0.5,  # High
                3: 1.0,  # Normal
                2: 1.5,  # Low
                1: 2.0   # Lowest
            }
            
            adjusted_wait = base_wait * priority_multiplier.get(priority, 1.0)
            
            # Factor in current queue length
            all_agents = self.agent_cache.get_all_agent_statuses()
            total_queue_length = sum(
                len(self.agent_cache.get_agent_workload(agent_id)["interactions"])
                for agent_id in all_agents.keys()
            )
            
            queue_factor = 1 + (total_queue_length * 0.1)
            final_wait_time = int(adjusted_wait * queue_factor)
            
            return max(30, final_wait_time)  # Minimum 30 seconds
        
        except Exception as e:
            print(f"Error estimating wait time: {e}")
            return 300  # Default 5 minutes
    
    def update_agent_performance(self, agent_id: str, performance_data: dict) -> bool:
        """Update agent performance metrics for routing decisions"""
        try:
            if agent_id not in self.performance_metrics:
                self.performance_metrics[agent_id] = {}
            
            self.performance_metrics[agent_id].update(performance_data)
            return True
        except Exception as e:
            print(f"Error updating agent performance for {agent_id}: {e}")
            return False
    
    def get_routing_analytics(self, time_period: str = "daily") -> dict:
        """Get routing analytics and performance metrics"""
        try:
            total_routes = len(self.routing_history)
            successful_routes = sum(1 for route in self.routing_history.values() if route.get("success", True))
            
            # Calculate average compatibility scores
            compatibility_scores = [
                route["compatibility_score"] 
                for route in self.routing_history.values() 
                if "compatibility_score" in route
            ]
            
            avg_compatibility = sum(compatibility_scores) / len(compatibility_scores) if compatibility_scores else 0
            
            return {
                "total_interactions_routed": total_routes,
                "successful_routes": successful_routes,
                "routing_success_rate": successful_routes / total_routes if total_routes > 0 else 0,
                "average_compatibility_score": avg_compatibility,
                "agent_utilization": self._calculate_agent_utilization(),
                "generated_at": datetime.utcnow().isoformat()
            }
        except Exception as e:
            print(f"Error getting routing analytics: {e}")
            return {}
    
    def _calculate_agent_utilization(self) -> dict:
        """Calculate agent utilization metrics"""
        all_agents = self.agent_cache.get_all_agent_statuses()
        total_agents = len(all_agents)
        
        if total_agents == 0:
            return {"total_agents": 0, "utilization_rate": 0}
        
        busy_agents = sum(1 for status in all_agents.values() if status["status"] == "busy")
        available_agents = sum(1 for status in all_agents.values() if status["status"] == "available")
        
        return {
            "total_agents": total_agents,
            "busy_agents": busy_agents,
            "available_agents": available_agents,
            "utilization_rate": busy_agents / total_agents
        }

# Global instances
agent_status_cache = AgentStatusCache(memory_cache)
routing_engine = RoutingEngine(agent_status_cache)