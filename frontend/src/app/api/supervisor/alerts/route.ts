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

    // Mock alerts data
    const alerts = [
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
      },
      {
        id: 'alert_003',
        type: 'quality',
        severity: 'medium',
        title: 'Quality Score Below Target',
        description: 'Team quality score has dropped below 90% target',
        timestamp: new Date(Date.now() - 3600000).toISOString(),
        status: 'active',
        recommended_actions: [
          'Review recent quality assessments',
          'Schedule team coaching session',
          'Identify common quality issues'
        ],
        metrics: {
          current_value: 87.5,
          threshold: 90,
          unit: '%'
        }
      },
      {
        id: 'alert_004',
        type: 'system',
        severity: 'low',
        title: 'System Performance Degradation',
        description: 'CRM response times are slightly elevated',
        timestamp: new Date(Date.now() - 7200000).toISOString(),
        status: 'active',
        recommended_actions: [
          'Monitor system performance closely',
          'Consider clearing cache if issues persist',
          'Contact IT support if degradation continues'
        ],
        metrics: {
          current_value: 2.8,
          threshold: 2.0,
          unit: 's'
        }
      },
      {
        id: 'alert_005',
        type: 'performance',
        severity: 'critical',
        title: 'Service Level Critical',
        description: 'Service level has dropped to 72%, well below target',
        timestamp: new Date(Date.now() - 600000).toISOString(),
        status: 'active',
        recommended_actions: [
          'Immediately activate all available agents',
          'Consider emergency staffing protocols',
          'Notify management of critical situation',
          'Implement queue prioritization'
        ],
        metrics: {
          current_value: 72,
          threshold: 85,
          unit: '%'
        }
      }
    ];

    // Filter alerts based on time and add some randomization
    const activeAlerts = alerts.filter(alert => {
      // Simulate some alerts being resolved over time
      const ageInHours = (Date.now() - new Date(alert.timestamp).getTime()) / (1000 * 60 * 60);
      return ageInHours < 8 || Math.random() > 0.3;
    });

    return NextResponse.json({
      alerts: activeAlerts,
      timestamp: new Date().toISOString(),
      supervisor_id: supervisorId,
      summary: {
        total: activeAlerts.length,
        critical: activeAlerts.filter(a => a.severity === 'critical').length,
        high: activeAlerts.filter(a => a.severity === 'high').length,
        medium: activeAlerts.filter(a => a.severity === 'medium').length,
        low: activeAlerts.filter(a => a.severity === 'low').length,
        active: activeAlerts.filter(a => a.status === 'active').length,
        acknowledged: activeAlerts.filter(a => a.status === 'acknowledged').length
      }
    });

  } catch (error) {
    console.error('Error fetching alerts:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}