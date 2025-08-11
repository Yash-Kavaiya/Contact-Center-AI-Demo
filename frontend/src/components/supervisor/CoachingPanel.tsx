'use client';

import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { 
  GraduationCap, 
  TrendingUp, 
  TrendingDown, 
  User, 
  Clock, 
  Target,
  BookOpen,
  Play,
  CheckCircle,
  AlertTriangle,
  Star,
  MessageSquare
} from 'lucide-react';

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

interface CoachingPanelProps {
  recommendations: CoachingRecommendation[];
  isLoading: boolean;
  onCoachingAction: (recommendationId: string, action: 'schedule' | 'start' | 'complete' | 'view') => void;
}

const coachingTypeConfig = {
  skill_improvement: { 
    icon: Target, 
    color: 'text-blue-600', 
    bgColor: 'bg-blue-50',
    label: 'Skill Development'
  },
  performance_coaching: { 
    icon: TrendingUp, 
    color: 'text-green-600', 
    bgColor: 'bg-green-50',
    label: 'Performance'
  },
  compliance_training: { 
    icon: AlertTriangle, 
    color: 'text-red-600', 
    bgColor: 'bg-red-50',
    label: 'Compliance'
  },
  soft_skills: { 
    icon: MessageSquare, 
    color: 'text-purple-600', 
    bgColor: 'bg-purple-50',
    label: 'Soft Skills'
  }
};

const priorityConfig = {
  low: { 
    color: 'text-gray-600', 
    bgColor: 'bg-gray-100',
    label: 'Low Priority'
  },
  medium: { 
    color: 'text-blue-600', 
    bgColor: 'bg-blue-100',
    label: 'Medium Priority'
  },
  high: { 
    color: 'text-orange-600', 
    bgColor: 'bg-orange-100',
    label: 'High Priority'
  },
  urgent: { 
    color: 'text-red-600', 
    bgColor: 'bg-red-100',
    label: 'Urgent'
  }
};

export default function CoachingPanel({ 
  recommendations, 
  isLoading, 
  onCoachingAction 
}: CoachingPanelProps) {
  const [filter, setFilter] = useState<'all' | 'pending' | 'in_progress' | 'scheduled'>('pending');
  const [priorityFilter, setPriorityFilter] = useState<string>('all');

  const filteredRecommendations = recommendations.filter(rec => {
    const statusMatch = filter === 'all' || rec.status === filter;
    const priorityMatch = priorityFilter === 'all' || rec.priority === priorityFilter;
    return statusMatch && priorityMatch;
  });

  const getTimeAgo = (timestamp: string) => {
    const now = new Date();
    const createdTime = new Date(timestamp);
    const diffMs = now.getTime() - createdTime.getTime();
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));
    
    if (diffDays === 0) return 'Today';
    if (diffDays === 1) return 'Yesterday';
    return `${diffDays} days ago`;
  };

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>AI Coaching Recommendations</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {[...Array(3)].map((_, i) => (
              <div key={i} className="animate-pulse">
                <div className="bg-gray-200 rounded h-24"></div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  const urgentRecommendations = filteredRecommendations.filter(rec => rec.priority === 'urgent').length;
  const highPriorityRecommendations = filteredRecommendations.filter(rec => rec.priority === 'high').length;

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <CardTitle className="flex items-center space-x-2">
              <GraduationCap className="w-5 h-5" />
              <span>AI Coaching Recommendations</span>
            </CardTitle>
            {urgentRecommendations > 0 && (
              <Badge variant="destructive" className="text-xs">
                {urgentRecommendations} Urgent
              </Badge>
            )}
            {highPriorityRecommendations > 0 && (
              <Badge variant="secondary" className="text-xs bg-orange-100 text-orange-700">
                {highPriorityRecommendations} High Priority
              </Badge>
            )}
          </div>
          
          {/* Filters */}
          <div className="flex items-center space-x-2">
            <select
              value={filter}
              onChange={(e) => setFilter(e.target.value as any)}
              className="text-xs border border-gray-300 rounded px-2 py-1"
            >
              <option value="all">All Status</option>
              <option value="pending">Pending</option>
              <option value="scheduled">Scheduled</option>
              <option value="in_progress">In Progress</option>
            </select>
            
            <select
              value={priorityFilter}
              onChange={(e) => setPriorityFilter(e.target.value)}
              className="text-xs border border-gray-300 rounded px-2 py-1"
            >
              <option value="all">All Priorities</option>
              <option value="urgent">Urgent</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
            </select>
          </div>
        </div>
      </CardHeader>
      
      <CardContent>
        {filteredRecommendations.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <CheckCircle className="w-12 h-12 mx-auto mb-4 text-green-300" />
            <p>No coaching recommendations</p>
            <p className="text-sm">All agents are performing well</p>
          </div>
        ) : (
          <div className="space-y-4 max-h-96 overflow-y-auto">
            {filteredRecommendations.map((recommendation) => {
              const typeConfig = coachingTypeConfig[recommendation.type];
              const priorityConfig = priorityConfig[recommendation.priority];
              const TypeIcon = typeConfig.icon;
              const improvementPotential = recommendation.performance_metrics.improvement_potential;

              return (
                <div 
                  key={recommendation.id} 
                  className={`border rounded-lg p-4 ${
                    recommendation.priority === 'urgent' ? 'border-red-300 bg-red-50' :
                    recommendation.priority === 'high' ? 'border-orange-300 bg-orange-50' :
                    'border-gray-200 bg-white'
                  }`}
                >
                  {/* Header */}
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-start space-x-3">
                      <div className={`p-2 rounded-full ${typeConfig.bgColor}`}>
                        <TypeIcon className={`w-4 h-4 ${typeConfig.color}`} />
                      </div>
                      
                      <div className="flex-1">
                        <div className="flex items-center space-x-2 mb-1">
                          <h4 className="font-medium text-gray-900">{recommendation.title}</h4>
                          <Badge 
                            variant="outline" 
                            className={`text-xs ${priorityConfig.color}`}
                          >
                            {priorityConfig.label}
                          </Badge>
                        </div>
                        
                        <div className="flex items-center space-x-2 mb-2">
                          <User className="w-3 h-3 text-gray-500" />
                          <span className="text-sm text-gray-600">{recommendation.agent_name}</span>
                          <Badge variant="secondary" className="text-xs">
                            {typeConfig.label}
                          </Badge>
                        </div>
                        
                        <p className="text-sm text-gray-600 mb-3">{recommendation.description}</p>
                      </div>
                    </div>
                    
                    {/* Status Badge */}
                    <Badge 
                      variant={recommendation.status === 'completed' ? 'default' : 'outline'}
                      className={`text-xs capitalize ${
                        recommendation.status === 'completed' ? 'bg-green-100 text-green-700' :
                        recommendation.status === 'in_progress' ? 'bg-blue-100 text-blue-700' :
                        recommendation.status === 'scheduled' ? 'bg-yellow-100 text-yellow-700' :
                        'bg-gray-100 text-gray-700'
                      }`}
                    >
                      {recommendation.status.replace('_', ' ')}
                    </Badge>
                  </div>

                  {/* Performance Metrics */}
                  <div className="bg-gray-50 rounded-lg p-3 mb-3">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-xs font-medium text-gray-700">Performance Impact</span>
                      <div className="flex items-center space-x-1">
                        {improvementPotential > 0 ? (
                          <TrendingUp className="w-3 h-3 text-green-500" />
                        ) : (
                          <TrendingDown className="w-3 h-3 text-red-500" />
                        )}
                        <span className="text-xs font-medium text-green-600">
                          +{improvementPotential}% potential
                        </span>
                      </div>
                    </div>
                    
                    <div className="grid grid-cols-3 gap-4 text-xs">
                      <div>
                        <p className="text-gray-500">Current Score</p>
                        <p className="font-medium">{recommendation.performance_metrics.current_score}%</p>
                      </div>
                      <div>
                        <p className="text-gray-500">Target Score</p>
                        <p className="font-medium">{recommendation.performance_metrics.target_score}%</p>
                      </div>
                      <div>
                        <p className="text-gray-500">Timeline</p>
                        <p className="font-medium">{recommendation.timeline}</p>
                      </div>
                    </div>
                  </div>

                  {/* Key Issues */}
                  {recommendation.identified_issues.length > 0 && (
                    <div className="mb-3">
                      <p className="text-xs font-medium text-gray-700 mb-1">Key Issues:</p>
                      <div className="flex flex-wrap gap-1">
                        {recommendation.identified_issues.slice(0, 3).map((issue, index) => (
                          <Badge key={index} variant="outline" className="text-xs text-red-600 border-red-200">
                            {issue}
                          </Badge>
                        ))}
                        {recommendation.identified_issues.length > 3 && (
                          <Badge variant="outline" className="text-xs">
                            +{recommendation.identified_issues.length - 3} more
                          </Badge>
                        )}
                      </div>
                    </div>
                  )}

                  {/* AI Insights */}
                  {recommendation.ai_insights.length > 0 && (
                    <div className="mb-3">
                      <p className="text-xs font-medium text-gray-700 mb-1">AI Insights:</p>
                      <div className="bg-blue-50 rounded p-2">
                        <p className="text-xs text-blue-800">
                          {recommendation.ai_insights[0]}
                        </p>
                        {recommendation.ai_insights.length > 1 && (
                          <p className="text-xs text-blue-600 mt-1">
                            +{recommendation.ai_insights.length - 1} more insights
                          </p>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Training Recommendations */}
                  {recommendation.recommended_training.length > 0 && (
                    <div className="mb-3">
                      <p className="text-xs font-medium text-gray-700 mb-1">Recommended Training:</p>
                      <ul className="text-xs text-gray-600 space-y-1">
                        {recommendation.recommended_training.slice(0, 2).map((training, index) => (
                          <li key={index} className="flex items-start space-x-1">
                            <BookOpen className="w-3 h-3 text-gray-400 mt-0.5" />
                            <span>{training}</span>
                          </li>
                        ))}
                        {recommendation.recommended_training.length > 2 && (
                          <li className="text-gray-500 italic ml-4">
                            +{recommendation.recommended_training.length - 2} more modules
                          </li>
                        )}
                      </ul>
                    </div>
                  )}

                  {/* Metadata */}
                  <div className="flex items-center justify-between text-xs text-gray-500 mb-3">
                    <div className="flex items-center space-x-1">
                      <Clock className="w-3 h-3" />
                      <span>Created {getTimeAgo(recommendation.created_at)}</span>
                    </div>
                    <div className="flex items-center space-x-1">
                      <Star className="w-3 h-3" />
                      <span>{recommendation.expected_improvement}</span>
                    </div>
                  </div>

                  {/* Action Buttons */}
                  <div className="flex items-center space-x-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => onCoachingAction(recommendation.id, 'view')}
                      className="text-xs"
                    >
                      View Details
                    </Button>
                    
                    {recommendation.status === 'pending' && (
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => onCoachingAction(recommendation.id, 'schedule')}
                        className="text-xs text-blue-600 border-blue-300"
                      >
                        <Clock className="w-3 h-3 mr-1" />
                        Schedule
                      </Button>
                    )}
                    
                    {recommendation.status === 'scheduled' && (
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => onCoachingAction(recommendation.id, 'start')}
                        className="text-xs text-green-600 border-green-300"
                      >
                        <Play className="w-3 h-3 mr-1" />
                        Start Session
                      </Button>
                    )}
                    
                    {recommendation.status === 'in_progress' && (
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => onCoachingAction(recommendation.id, 'complete')}
                        className="text-xs text-purple-600 border-purple-300"
                      >
                        <CheckCircle className="w-3 h-3 mr-1" />
                        Mark Complete
                      </Button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </CardContent>
    </Card>
  );
}