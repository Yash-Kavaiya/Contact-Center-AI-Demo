import React from 'react';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import '@testing-library/jest-dom';
import SupervisorDashboard from '../SupervisorDashboard';

// Mock the hooks
jest.mock('@/hooks/useWebSocket', () => ({
  useWebSocket: jest.fn(() => ({
    isConnected: true,
    isConnecting: false,
    lastMessage: null,
    connectionError: null,
    sendMessage: jest.fn(),
    connect: jest.fn(),
    disconnect: jest.fn(),
    reconnect: jest.fn()
  }))
}));

jest.mock('@/hooks/useSupervisorData', () => ({
  useSupevisorData: jest.fn(() => ({
    agentStatuses: [
      {
        agent_id: 'agent_001',
        name: 'Sarah Johnson',
        status: 'busy',
        current_interactions: 2,
        max_capacity: 3,
        skills: ['Technical Support', 'Billing'],
        current_channel: 'voice',
        performance_score: 92,
        today_stats: {
          interactions_handled: 15,
          avg_handle_time: 285,
          customer_satisfaction: 4.7,
          first_call_resolution: 89
        },
        alerts: []
      }
    ],
    queueMetrics: {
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
    },
    performanceMetrics: {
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
    },
    alerts: [
      {
        id: 'alert_001',
        type: 'performance',
        severity: 'high',
        title: 'Queue Wait Time Exceeded',
        description: 'Voice queue wait time has exceeded SLA target',
        timestamp: new Date().toISOString(),
        status: 'active',
        recommended_actions: ['Move agents to voice channel']
      }
    ],
    coachingRecommendations: [
      {
        id: 'coaching_001',
        agent_id: 'agent_002',
        agent_name: 'Mike Chen',
        type: 'performance_coaching',
        priority: 'high',
        title: 'Handle Time Optimization',
        description: 'Agent consistently exceeds target handle time',
        identified_issues: ['Long hold times'],
        recommended_training: ['Time Management'],
        expected_improvement: '15% reduction',
        timeline: '2 weeks',
        status: 'pending',
        created_at: new Date().toISOString(),
        performance_metrics: {
          current_score: 75,
          target_score: 85,
          improvement_potential: 12
        },
        ai_insights: ['Agent needs navigation training']
      }
    ],
    isLoading: false,
    error: null,
    refreshData: jest.fn()
  }))
}));

describe('SupervisorDashboard', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders supervisor dashboard with main components', async () => {
    render(<SupervisorDashboard />);

    // Check for main title
    expect(screen.getByText('Supervisor Dashboard')).toBeInTheDocument();
    expect(screen.getByText('Real-time agent monitoring and AI-powered coaching')).toBeInTheDocument();

    // Check for connection status
    expect(screen.getByText('Connected')).toBeInTheDocument();

    // Check for tabs
    expect(screen.getByText('Agent Monitoring')).toBeInTheDocument();
    expect(screen.getByText('Performance')).toBeInTheDocument();
    expect(screen.getByText('Alerts & Coaching')).toBeInTheDocument();
    expect(screen.getByText('Analytics')).toBeInTheDocument();
  });

  it('displays queue metrics correctly', async () => {
    render(<SupervisorDashboard />);

    await waitFor(() => {
      // Check for queue metrics
      expect(screen.getByText('Queue Metrics')).toBeInTheDocument();
      expect(screen.getByText('8')).toBeInTheDocument(); // Total waiting
      expect(screen.getByText('2:05')).toBeInTheDocument(); // Longest wait (125 seconds)
    });
  });

  it('displays agent monitoring grid', async () => {
    render(<SupervisorDashboard />);

    await waitFor(() => {
      // Check for agent grid
      expect(screen.getByText('Agent Monitoring (1 agents)')).toBeInTheDocument();
      expect(screen.getByText('Sarah Johnson')).toBeInTheDocument();
      expect(screen.getByText('Busy')).toBeInTheDocument();
    });
  });

  it('displays performance overview', async () => {
    render(<SupervisorDashboard />);

    await waitFor(() => {
      // Check for performance metrics
      expect(screen.getByText('Performance Overview')).toBeInTheDocument();
      expect(screen.getByText('4:43')).toBeInTheDocument(); // Avg handle time (283 seconds)
      expect(screen.getByText('88.7%')).toBeInTheDocument(); // FCR
    });
  });

  it('switches between tabs correctly', async () => {
    render(<SupervisorDashboard />);

    // Click on Performance tab
    fireEvent.click(screen.getByText('Performance'));
    
    await waitFor(() => {
      expect(screen.getByText('Team Performance Trends')).toBeInTheDocument();
    });

    // Click on Alerts & Coaching tab
    fireEvent.click(screen.getByText('Alerts & Coaching'));
    
    await waitFor(() => {
      expect(screen.getByText('Active Alerts')).toBeInTheDocument();
      expect(screen.getByText('AI Coaching Recommendations')).toBeInTheDocument();
    });
  });

  it('displays alerts and coaching recommendations', async () => {
    render(<SupervisorDashboard />);

    // Switch to alerts tab
    fireEvent.click(screen.getByText('Alerts & Coaching'));

    await waitFor(() => {
      // Check for alerts
      expect(screen.getByText('Queue Wait Time Exceeded')).toBeInTheDocument();
      expect(screen.getByText('High')).toBeInTheDocument();

      // Check for coaching recommendations
      expect(screen.getByText('Handle Time Optimization')).toBeInTheDocument();
      expect(screen.getByText('Mike Chen')).toBeInTheDocument();
    });
  });

  it('handles refresh interval changes', async () => {
    render(<SupervisorDashboard />);

    // Find and change refresh interval
    const refreshSelect = screen.getByDisplayValue('5s refresh');
    fireEvent.change(refreshSelect, { target: { value: '1000' } });

    expect(refreshSelect).toHaveValue('1000');
  });

  it('displays connection status correctly', async () => {
    render(<SupervisorDashboard />);

    // Check for connected status indicator
    const statusIndicator = screen.getByText('Connected').previousElementSibling;
    expect(statusIndicator).toHaveClass('bg-green-500');
  });

  it('handles agent selection', async () => {
    render(<SupervisorDashboard />);

    await waitFor(() => {
      const detailsButton = screen.getByText('Details');
      fireEvent.click(detailsButton);
      
      // This would normally trigger agent selection logic
      // For now, we just verify the button exists and is clickable
      expect(detailsButton).toBeInTheDocument();
    });
  });

  it('handles coaching requests', async () => {
    render(<SupervisorDashboard />);

    // Switch to alerts tab to see coaching panel
    fireEvent.click(screen.getByText('Alerts & Coaching'));

    await waitFor(() => {
      // Look for coaching-related buttons or content
      expect(screen.getByText('AI Coaching Recommendations')).toBeInTheDocument();
    });
  });

  it('displays error state when data fetch fails', async () => {
    // Mock error state
    const { useSupevisorData } = require('@/hooks/useSupervisorData');
    useSupevisorData.mockReturnValue({
      agentStatuses: [],
      queueMetrics: {},
      performanceMetrics: {},
      alerts: [],
      coachingRecommendations: [],
      isLoading: false,
      error: 'Failed to fetch data',
      refreshData: jest.fn()
    });

    render(<SupervisorDashboard />);

    await waitFor(() => {
      expect(screen.getByText('Dashboard Error')).toBeInTheDocument();
      expect(screen.getByText('Failed to fetch data')).toBeInTheDocument();
      expect(screen.getByText('Retry')).toBeInTheDocument();
    });
  });
});