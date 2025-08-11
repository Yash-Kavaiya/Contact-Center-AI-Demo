import { NextRequest, NextResponse } from 'next/server';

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

    // Mock performance metrics with some randomization
    const baseMetrics = {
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
    };

    // Add some randomization to simulate real-time changes
    const metrics = {
      ...baseMetrics,
      team_performance: {
        avg_handle_time: Math.max(200, baseMetrics.team_performance.avg_handle_time + Math.floor((Math.random() - 0.5) * 20)),
        first_call_resolution: Math.max(75, Math.min(100, baseMetrics.team_performance.first_call_resolution + (Math.random() - 0.5) * 3)),
        customer_satisfaction: Math.max(3.5, Math.min(5.0, baseMetrics.team_performance.customer_satisfaction + (Math.random() - 0.5) * 0.2)),
        quality_score: Math.max(80, Math.min(100, baseMetrics.team_performance.quality_score + (Math.random() - 0.5) * 2)),
        adherence_score: Math.max(85, Math.min(100, baseMetrics.team_performance.adherence_score + (Math.random() - 0.5) * 2))
      },
      agent_count: {
        total: baseMetrics.agent_count.total,
        available: Math.max(0, baseMetrics.agent_count.available + Math.floor((Math.random() - 0.5) * 2)),
        busy: Math.max(0, baseMetrics.agent_count.busy + Math.floor((Math.random() - 0.5) * 2)),
        break: Math.max(0, baseMetrics.agent_count.break + Math.floor((Math.random() - 0.5) * 1)),
        offline: Math.max(0, baseMetrics.agent_count.offline + Math.floor((Math.random() - 0.5) * 1))
      }
    };

    // Ensure agent counts add up correctly
    const totalCounted = metrics.agent_count.available + metrics.agent_count.busy + 
                        metrics.agent_count.break + metrics.agent_count.offline;
    if (totalCounted !== metrics.agent_count.total) {
      const diff = metrics.agent_count.total - totalCounted;
      metrics.agent_count.available = Math.max(0, metrics.agent_count.available + diff);
    }

    return NextResponse.json({
      metrics,
      timestamp: new Date().toISOString(),
      supervisor_id: supervisorId
    });

  } catch (error) {
    console.error('Error fetching performance metrics:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}