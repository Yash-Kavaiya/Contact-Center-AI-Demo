import { NextRequest, NextResponse } from 'next/server';

// Mock agent data for development
const mockAgents = [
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
  },
  {
    agent_id: 'agent_004',
    name: 'David Kim',
    status: 'busy',
    current_interactions: 1,
    max_capacity: 2,
    skills: ['Technical Support', 'Escalations', 'Korean', 'English'],
    current_channel: 'chat',
    interaction_start_time: new Date(Date.now() - 180000).toISOString(),
    performance_score: 89,
    today_stats: {
      interactions_handled: 14,
      avg_handle_time: 295,
      customer_satisfaction: 4.6,
      first_call_resolution: 87
    },
    alerts: []
  },
  {
    agent_id: 'agent_005',
    name: 'Lisa Thompson',
    status: 'training',
    current_interactions: 0,
    max_capacity: 3,
    skills: ['New Hire', 'Customer Service', 'English'],
    performance_score: 78,
    today_stats: {
      interactions_handled: 8,
      avg_handle_time: 380,
      customer_satisfaction: 4.3,
      first_call_resolution: 75
    },
    alerts: [
      {
        type: 'coaching',
        severity: 'low',
        message: 'New hire requires additional support'
      }
    ]
  },
  {
    agent_id: 'agent_006',
    name: 'James Wilson',
    status: 'offline',
    current_interactions: 0,
    max_capacity: 2,
    skills: ['Technical Support', 'Billing', 'English'],
    performance_score: 91,
    today_stats: {
      interactions_handled: 16,
      avg_handle_time: 270,
      customer_satisfaction: 4.7,
      first_call_resolution: 90
    },
    alerts: []
  }
];

export async function GET(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url);
    const supervisorId = searchParams.get('supervisor_id');

    if (!supervisorId) {
      return NextResponse.json(
        { error: 'supervisor_id is required' },
        { status: 400 }
      );
    }

    // In a real implementation, you would:
    // 1. Validate supervisor permissions
    // 2. Fetch agents assigned to this supervisor from database
    // 3. Get real-time status from backend service
    
    // For now, return mock data with some randomization for demo
    const agents = mockAgents.map(agent => ({
      ...agent,
      // Add some randomization to make it feel more real-time
      performance_score: Math.max(70, Math.min(100, agent.performance_score + (Math.random() - 0.5) * 2)),
      today_stats: {
        ...agent.today_stats,
        interactions_handled: agent.today_stats.interactions_handled + Math.floor(Math.random() * 3),
        avg_handle_time: Math.max(180, agent.today_stats.avg_handle_time + Math.floor((Math.random() - 0.5) * 30))
      }
    }));

    return NextResponse.json({
      agents,
      timestamp: new Date().toISOString(),
      supervisor_id: supervisorId
    });

  } catch (error) {
    console.error('Error fetching agent data:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}