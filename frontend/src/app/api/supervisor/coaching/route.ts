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

    // Mock coaching recommendations
    const recommendations = [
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
      },
      {
        id: 'coaching_002',
        agent_id: 'agent_005',
        agent_name: 'Lisa Thompson',
        type: 'skill_improvement',
        priority: 'urgent',
        title: 'New Hire Development Plan',
        description: 'New agent requires structured development to meet performance standards',
        identified_issues: ['Product knowledge gaps', 'Confidence in complex scenarios', 'System proficiency'],
        recommended_training: ['Product Knowledge Certification', 'Scenario-Based Training', 'System Mastery Course'],
        expected_improvement: 'Meet standard performance metrics within 30 days',
        timeline: '4 weeks',
        status: 'scheduled',
        created_at: new Date(Date.now() - 172800000).toISOString(),
        performance_metrics: {
          current_score: 68,
          target_score: 80,
          improvement_potential: 18
        },
        ai_insights: [
          'Agent shows strong customer empathy but lacks technical confidence',
          'Performance improves significantly with supervisor support',
          'Quick learner with high potential for improvement'
        ]
      },
      {
        id: 'coaching_003',
        agent_id: 'agent_001',
        agent_name: 'Sarah Johnson',
        type: 'soft_skills',
        priority: 'medium',
        title: 'Advanced Communication Skills',
        description: 'High-performing agent ready for advanced communication training',
        identified_issues: ['Handling difficult customers', 'De-escalation techniques', 'Emotional intelligence'],
        recommended_training: ['Advanced De-escalation', 'Emotional Intelligence Workshop', 'Leadership Communication'],
        expected_improvement: 'Prepare for team lead role',
        timeline: '3 weeks',
        status: 'in_progress',
        created_at: new Date(Date.now() - 259200000).toISOString(),
        performance_metrics: {
          current_score: 92,
          target_score: 95,
          improvement_potential: 5
        },
        ai_insights: [
          'Excellent technical skills and customer satisfaction scores',
          'Natural mentor to other team members',
          'Ready for leadership development opportunities'
        ]
      },
      {
        id: 'coaching_004',
        agent_id: 'agent_004',
        agent_name: 'David Kim',
        type: 'compliance_training',
        priority: 'medium',
        title: 'Compliance Refresher',
        description: 'Regular compliance training update required',
        identified_issues: ['Updated regulations', 'New compliance procedures', 'Documentation requirements'],
        recommended_training: ['Compliance Update Course', 'Documentation Best Practices', 'Regulatory Changes Workshop'],
        expected_improvement: 'Maintain 100% compliance score',
        timeline: '1 week',
        status: 'pending',
        created_at: new Date(Date.now() - 432000000).toISOString(),
        performance_metrics: {
          current_score: 89,
          target_score: 95,
          improvement_potential: 7
        },
        ai_insights: [
          'Strong performer with minor compliance gaps',
          'Quick to adapt to new procedures',
          'Good candidate for compliance mentoring role'
        ]
      }
    ];

    // Add some randomization to simulate dynamic recommendations
    const activeRecommendations = recommendations.filter(rec => {
      // Simulate some recommendations being completed
      return Math.random() > 0.2;
    });

    return NextResponse.json({
      recommendations: activeRecommendations,
      timestamp: new Date().toISOString(),
      supervisor_id: supervisorId,
      summary: {
        total: activeRecommendations.length,
        urgent: activeRecommendations.filter(r => r.priority === 'urgent').length,
        high: activeRecommendations.filter(r => r.priority === 'high').length,
        medium: activeRecommendations.filter(r => r.priority === 'medium').length,
        low: activeRecommendations.filter(r => r.priority === 'low').length,
        pending: activeRecommendations.filter(r => r.status === 'pending').length,
        scheduled: activeRecommendations.filter(r => r.status === 'scheduled').length,
        in_progress: activeRecommendations.filter(r => r.status === 'in_progress').length,
        completed: activeRecommendations.filter(r => r.status === 'completed').length
      }
    });

  } catch (error) {
    console.error('Error fetching coaching recommendations:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}