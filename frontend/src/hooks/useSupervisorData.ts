'use client';

import { useState, useEffect, useCallback } from 'react';

// Types for supervisor data
interface AgentStatus {
  agent_id: string;
  name: string;
  status: 'available' | 'busy' | 'break' | 'offline' | 'training';
  current_interactions: number;
  max_capacity: number;
  skills: string[];
  current_channel?: 'voice' | 'chat' | 'email' | 'video' | 'messaging';
  interaction_start_time?: string;
  break_end_time?: string;
  performance_score: number;
  today_stats: {
    interactions_handled: number;
    avg_handle_time: number;
    customer_satisfaction: number;
    first_call_resolution: number;
  };
  alerts: Array<{
    type: 'performance' | 'compliance' | 'coaching';
    severity: 'low' | 'medium' | 'high';
    message: string;
  }>;
}

interface QueueMetrics {
  total_waiting: number;
  longest_wait_time: number;
  average_wait_time: number;
  service_level: number;
  abandonment_rate: number;
  channels: {
    voice: {
      waiting: number;
      avg_wait: number;
      agents_available: number;
      agents_busy: number;
    };
    chat: {
      waiting: number;
      avg_wait: number;
      agents_available: number;
      agents_busy: number;
    };
    email: {
      waiting: number;
      avg_wait: number;
      agents_available: number;
      agents_busy: number;
    };
    video: {
      waiting: number;
      avg_wait: number;
      agents_available: number;
      agents_busy: number;
    };
  };
  sla_targets: {
    service_level_target: number;
    avg_wait_target: number;
    abandonment_target: number;
  };
}

interface PerformanceMetrics {
  team_performance: {
    avg_handle_time: number;
    first_call_resolution: number;
    customer_satisfaction: number;
    quality_score: number;
    adherence_score: number;
  };
  trends: {
    handle_time_trend: number;
    fcr_trend: number;
    csat_trend: number;
    quality_trend: number;
  };
  targets: {
    avg_handle_time_target: number;
    fcr_target: number;
    csat_target: number;
    quality_target: number;
    adherence_target: number;
  };
  agent_count: {
    total: number;
    available: number;
    busy: number;
    break: number;
    offline: number;
  };
}

interface Alert {
  id: string;
  type: 'performance' | 'compliance' | 'system' | 'quality';
  severity: 'low' | 'medium' | 'high' | 'critical';
  title: string;
  description: string;
  agent_id?: string;
  agent_name?: string;
  timestamp: string;
  status: 'active' | 'acknowledged' | 'resolved';
  recommended_actions: string[];
  metrics?: {
    current_value: number;
    threshold: number;
    unit: string;
  };
}

interface CoachingRecommendation {
  id: string;
  agent_id: string;
  agent_name: string;
  type: 'skill_improvement' | 'performance_coaching' | 'compliance_training' | 'soft_skills';
  priority: 'low' | 'medium' | 'high' | 'urgent';
  title: string;
  description: string;
  identified_issues: string[];
  recommended_training: string[];
  expected_improvement: string;
  timeline: string;
  status: 'pending' | 'in_progress' | 'completed' | 'scheduled';
  created_at: string;
  performance_metrics: {
    current_score: number;
    target_score: number;
    improvement_potential: number;
  };
  ai_insights: string[];
}

interface UseSupervisorDataReturn {
  agentStatuses: AgentStatus[];
  queueMetrics: QueueMetrics;
  performanceMetrics: PerformanceMetrics;
  alerts: Alert[];
  coachingRecommendations: CoachingRecommendation[];
  isLoading: boolean;
  error: string | null;
  refreshData: () => void;
}

export function useSupervisorData(
  supervisorId: string,
  refreshInterval: number = 5000
): UseSupervisorDataReturn {
  const [agentStatuses, setAgentStatuses] = useState<AgentStatus[]>([]);
  const [queueMetrics, setQueueMetrics] = useState<QueueMetrics>({
    total_waiting: 0,
    longest_wait_time: 0,
    average_wait_time: 0,
    service_level: 0,
    abandonment_rate: 0,
    channels: {
      voice: { waiting: 0, avg_wait: 0, agents_available: 0, agents_busy: 0 },
      chat: { waiting: 0, avg_wait: 0, agents_available: 0, agents_busy: 0 },
      email: { waiting: 0, avg_wait: 0, agents_available: 0, agents_busy: 0 },
      video: { waiting: 0, avg_wait: 0, agents_available: 0, agents_busy: 0 }
    },
    sla_targets: {
      service_level_target: 80,
      avg_wait_target: 30,
      abandonment_target: 5
    }
  });
  const [performanceMetrics, setPerformanceMetrics] = useState<PerformanceMetrics>({
    team_performance: {
      avg_handle_time: 0,
      first_call_resolution: 0,
      customer_satisfaction: 0,
      quality_score: 0,
      adherence_score: 0
    },
    trends: {
      handle_time_trend: 0,
      fcr_trend: 0,
      csat_trend: 0,
      quality_trend: 0
    },
    targets: {
      avg_handle_time_target: 300,
      fcr_target: 85,
      csat_target: 4.5,
      quality_target: 90,
      adherence_target: 95
    },
    agent_count: {
      total: 0,
      available: 0,
      busy: 0,
      break: 0,
      offline: 0
    }
  });
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [coachingRecommendations, setCoachingRecommendations] = useState<CoachingRecommendation[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchSupervisorData = useCallback(async () => {
    try {
      setError(null);
      
      // Fetch all supervisor data in parallel
      const [
        agentResponse,
        queueResponse,
        performanceResponse,
        alertsResponse,
        coachingResponse
      ] = await Promise.all([
        fetch(`/api/supervisor/agents?supervisor_id=${supervisorId}`),
        fetch(`/api/supervisor/queue-metrics?supervisor_id=${supervisorId}`),
        fetch(`/api/supervisor/performance?supervisor_id=${supervisorId}`),
        fetch(`/api/supervisor/alerts?supervisor_id=${supervisorId}`),
        fetch(`/api/supervisor/coaching?supervisor_id=${supervisorId}`)
      ]);

      // Check for errors
      if (!agentResponse.ok || !queueResponse.ok || !performanceResponse.ok || 
          !alertsResponse.ok || !coachingResponse.ok) {
        throw new Error('Failed to fetch supervisor data');
      }

      // Parse responses
      const [
        agentData,
        queueData,
        performanceData,
        alertsData,
        coachingData
      ] = await Promise.all([
        agentResponse.json(),
        queueResponse.json(),
        performanceResponse.json(),
        alertsResponse.json(),
        coachingResponse.json()
      ]);

      // Update state
      setAgentStatuses(agentData.agents || []);
      setQueueMetrics(queueData.metrics || queueMetrics);
      setPerformanceMetrics(performanceData.metrics || performanceMetrics);
      setAlerts(alertsData.alerts || []);
      setCoachingRecommendations(coachingData.recommendations || []);
      
    } catch (err) {
      console.error('Error fetching supervisor data:', err);
      setError(err instanceof Error ? err.message : 'Failed to fetch data');
      
      // Set mock data for development
      setMockData();
    } finally {
      setIsLoading(false);
    }
  }, [supervisorId]);

  const setMockData = useCallback(() => {
    // Mock agent data
    setAgentStatuses([
      {
        agent_id: 'agent_001',
        name: 'Sarah Johnson',
        status: 'busy',
        current_interactions: 2,
        max_capacity: 3,
        skills: ['Technical Support', 'Billing', 'English'],
        current_channel: 'voice',
        interaction_start_time: new Date(Date.now() - 300000).toISOString(),
        performance_score: 92,
        today_stats: {
          interactions_handled: 15,
          avg_handle_time: 285,
          customer_satisfaction: 4.7,
          first_call_resolution: 89
        },
        alerts: []
      },
      {
        agent_id: 'agent_002',
        name: 'Mike Chen',
        status: 'available',
        current_interactions: 0,
        max_capacity: 2,
        skills: ['Sales', 'Product Support', 'English', 'Mandarin'],
        performance_score: 87,
        today_stats: {
          interactions_handled: 12,
          avg_handle_time: 320,
          customer_satisfaction: 4.5,
          first_call_resolution: 85
        },
        alerts: [
          {
            type: 'performance',
            severity: 'medium',
            message: 'Handle time above target'
          }
        ]
      },
      {
        agent_id: 'agent_003',
        name: 'Emily Rodriguez',
        status: 'break',
        current_interactions: 0,
        max_capacity: 3,
        skills: ['Customer Service', 'Complaints', 'Spanish', 'English'],
        break_end_time: new Date(Date.now() + 600000).toISOString(),
        performance_score: 95,
        today_stats: {
          interactions_handled: 18,
          avg_handle_time: 245,
          customer_satisfaction: 4.8,
          first_call_resolution: 92
        },
        alerts: []
      }
    ]);

    // Mock queue metrics
    setQueueMetrics({
      total_waiting: 8,
      longest_wait_time: 125,
      average_wait_time: 45,
      service_level: 87.5,
      abandonment_rate: 3.2,
      channels: {
        voice: { waiting: 5, avg_wait: 52, agents_available: 2, agents_busy: 4 },
        chat: { waiting: 2, avg_wait: 28, agents_available: 3, agents_busy: 2 },
        email: { waiting: 1, avg_wait: 15, agents_available: 1, agents_busy: 1 },
        video: { waiting: 0, avg_wait: 0, agents_available: 1, agents_busy: 0 }
      },
      sla_targets: {
        service_level_target: 85,
        avg_wait_target: 30,
        abandonment_target: 5
      }
    });

    // Mock performance metrics
    setPerformanceMetrics({
      team_performance: {
        avg_handle_time: 283,
        first_call_resolution: 88.7,
        customer_satisfaction: 4.6,
        quality_score: 91.2,
        adherence_score: 94.5
      },
      trends: {
        handle_time_trend: -2.3,
        fcr_trend: 1.8,
        csat_trend: 0.2,
        quality_trend: 1.5
      },
      targets: {
        avg_handle_time_target: 300,
        fcr_target: 85,
        csat_target: 4.5,
        quality_target: 90,
        adherence_target: 95
      },
      agent_count: {
        total: 12,
        available: 4,
        busy: 6,
        break: 1,
        offline: 1
      }
    });

    // Mock alerts
    setAlerts([
      {
        id: 'alert_001',
        type: 'performance',
        severity: 'high',
        title: 'Queue Wait Time Exceeded',
        description: 'Voice queue wait time has exceeded SLA target for 15 minutes',
        timestamp: new Date(Date.now() - 900000).toISOString(),
        status: 'active',
        recommended_actions: [
          'Consider moving agents from other channels to voice',
          'Activate overflow routing to backup agents',
          'Send proactive notifications to waiting customers'
        ],
        metrics: {
          current_value: 52,
          threshold: 30,
          unit: 's'
        }
      },
      {
        id: 'alert_002',
        type: 'compliance',
        severity: 'medium',
        title: 'Agent Compliance Issue',
        description: 'Agent Mike Chen missed required compliance verification step',
        agent_id: 'agent_002',
        agent_name: 'Mike Chen',
        timestamp: new Date(Date.now() - 1800000).toISOString(),
        status: 'acknowledged',
        recommended_actions: [
          'Schedule immediate compliance refresher training',
          'Review recent interactions for similar issues',
          'Implement additional verification prompts'
        ]
      }
    ]);

    // Mock coaching recommendations
    setCoachingRecommendations([
      {
        id: 'coaching_001',
        agent_id: 'agent_002',
        agent_name: 'Mike Chen',
        type: 'performance_coaching',
        priority: 'high',
        title: 'Handle Time Optimization',
        description: 'Agent consistently exceeds target handle time, impacting team efficiency',
        identified_issues: ['Long hold times', 'Repetitive explanations', 'Inefficient navigation'],
        recommended_training: ['Time Management Techniques', 'System Navigation Shortcuts', 'Concise Communication'],
        expected_improvement: '15% reduction in handle time',
        timeline: '2 weeks',
        status: 'pending',
        created_at: new Date(Date.now() - 86400000).toISOString(),
        performance_metrics: {
          current_score: 75,
          target_score: 85,
          improvement_potential: 12
        },
        ai_insights: [
          'Agent spends 23% more time on system navigation than team average',
          'Customer satisfaction remains high despite longer handle times',
          'Most improvement opportunity in technical support interactions'
        ]
      }
    ]);
  }, []);

  const refreshData = useCallback(() => {
    setIsLoading(true);
    fetchSupervisorData();
  }, [fetchSupervisorData]);

  // Initial data fetch
  useEffect(() => {
    fetchSupervisorData();
  }, [fetchSupervisorData]);

  // Set up refresh interval
  useEffect(() => {
    if (refreshInterval > 0) {
      const interval = setInterval(fetchSupervisorData, refreshInterval);
      return () => clearInterval(interval);
    }
  }, [fetchSupervisorData, refreshInterval]);

  return {
    agentStatuses,
    queueMetrics,
    performanceMetrics,
    alerts,
    coachingRecommendations,
    isLoading,
    error,
    refreshData
  };
}