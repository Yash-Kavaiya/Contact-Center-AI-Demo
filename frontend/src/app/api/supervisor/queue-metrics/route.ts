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

    // Mock queue metrics with some randomization for real-time feel
    const baseMetrics = {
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
    };

    // Add some randomization to simulate real-time changes
    const metrics = {
      ...baseMetrics,
      total_waiting: Math.max(0, baseMetrics.total_waiting + Math.floor((Math.random() - 0.5) * 4)),
      longest_wait_time: Math.max(0, baseMetrics.longest_wait_time + Math.floor((Math.random() - 0.5) * 30)),
      average_wait_time: Math.max(0, baseMetrics.average_wait_time + Math.floor((Math.random() - 0.5) * 15)),
      service_level: Math.max(70, Math.min(100, baseMetrics.service_level + (Math.random() - 0.5) * 5)),
      abandonment_rate: Math.max(0, Math.min(10, baseMetrics.abandonment_rate + (Math.random() - 0.5) * 1)),
      channels: {
        voice: {
          ...baseMetrics.channels.voice,
          waiting: Math.max(0, baseMetrics.channels.voice.waiting + Math.floor((Math.random() - 0.5) * 3)),
          avg_wait: Math.max(0, baseMetrics.channels.voice.avg_wait + Math.floor((Math.random() - 0.5) * 10))
        },
        chat: {
          ...baseMetrics.channels.chat,
          waiting: Math.max(0, baseMetrics.channels.chat.waiting + Math.floor((Math.random() - 0.5) * 2)),
          avg_wait: Math.max(0, baseMetrics.channels.chat.avg_wait + Math.floor((Math.random() - 0.5) * 8))
        },
        email: {
          ...baseMetrics.channels.email,
          waiting: Math.max(0, baseMetrics.channels.email.waiting + Math.floor((Math.random() - 0.5) * 1)),
          avg_wait: Math.max(0, baseMetrics.channels.email.avg_wait + Math.floor((Math.random() - 0.5) * 5))
        },
        video: baseMetrics.channels.video
      }
    };

    return NextResponse.json({
      metrics,
      timestamp: new Date().toISOString(),
      supervisor_id: supervisorId
    });

  } catch (error) {
    console.error('Error fetching queue metrics:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}