'use client';

import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { 
  TrendingUp, 
  TrendingDown, 
  Users, 
  Clock, 
  Star, 
  Target,
  Activity,
  CheckCircle
} from 'lucide-react';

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

interface PerformanceOverviewProps {
  metrics: PerformanceMetrics;
  isLoading: boolean;
}

export default function PerformanceOverview({ 
  metrics, 
  isLoading 
}: PerformanceOverviewProps) {
  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const getPerformanceStatus = (value: number, target: number, isLowerBetter: boolean = false) => {
    const threshold = isLowerBetter ? target * 1.1 : target * 0.9;
    if (isLowerBetter) {
      return value <= target ? 'excellent' : value <= threshold ? 'good' : 'needs-improvement';
    } else {
      return value >= target ? 'excellent' : value >= threshold ? 'good' : 'needs-improvement';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'excellent': return 'text-green-600';
      case 'good': return 'text-blue-600';
      case 'needs-improvement': return 'text-red-600';
      default: return 'text-gray-600';
    }
  };

  const getTrendIcon = (trend: number) => {
    return trend > 0 ? TrendingUp : TrendingDown;
  };

  const getTrendColor = (trend: number, isLowerBetter: boolean = false) => {
    if (isLowerBetter) {
      return trend > 0 ? 'text-red-500' : 'text-green-500';
    } else {
      return trend > 0 ? 'text-green-500' : 'text-red-500';
    }
  };

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Performance Overview</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 gap-4">
            {[...Array(4)].map((_, i) => (
              <div key={i} className="animate-pulse">
                <div className="bg-gray-200 rounded h-20"></div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  const handleTimeStatus = getPerformanceStatus(
    metrics.team_performance.avg_handle_time, 
    metrics.targets.avg_handle_time_target, 
    true
  );
  const fcrStatus = getPerformanceStatus(
    metrics.team_performance.first_call_resolution, 
    metrics.targets.fcr_target
  );
  const csatStatus = getPerformanceStatus(
    metrics.team_performance.customer_satisfaction, 
    metrics.targets.csat_target
  );
  const qualityStatus = getPerformanceStatus(
    metrics.team_performance.quality_score, 
    metrics.targets.quality_target
  );

  return (
    <Card>
      <CardHeader>
        <CardTitle>Performance Overview</CardTitle>
      </CardHeader>
      
      <CardContent className="space-y-6">
        {/* Agent Status Summary */}
        <div className="bg-gray-50 rounded-lg p-4">
          <h4 className="font-medium text-gray-900 mb-3">Agent Status</h4>
          <div className="grid grid-cols-5 gap-4">
            <div className="text-center">
              <p className="text-2xl font-bold text-gray-900">{metrics.agent_count.total}</p>
              <p className="text-xs text-gray-600">Total</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-green-600">{metrics.agent_count.available}</p>
              <p className="text-xs text-gray-600">Available</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-red-600">{metrics.agent_count.busy}</p>
              <p className="text-xs text-gray-600">Busy</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-yellow-600">{metrics.agent_count.break}</p>
              <p className="text-xs text-gray-600">Break</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-gray-600">{metrics.agent_count.offline}</p>
              <p className="text-xs text-gray-600">Offline</p>
            </div>
          </div>
        </div>

        {/* Key Performance Metrics */}
        <div className="grid grid-cols-2 gap-4">
          {/* Average Handle Time */}
          <div className="bg-white border rounded-lg p-4">
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center space-x-2">
                <Clock className="w-5 h-5 text-blue-600" />
                <span className="text-sm font-medium">Avg Handle Time</span>
              </div>
              {React.createElement(getTrendIcon(metrics.trends.handle_time_trend), {
                className: `w-4 h-4 ${getTrendColor(metrics.trends.handle_time_trend, true)}`
              })}
            </div>
            <div className="flex items-baseline justify-between">
              <p className={`text-2xl font-bold ${getStatusColor(handleTimeStatus)}`}>
                {formatTime(metrics.team_performance.avg_handle_time)}
              </p>
              <p className="text-xs text-gray-500">
                Target: {formatTime(metrics.targets.avg_handle_time_target)}
              </p>
            </div>
            <Badge 
              variant={handleTimeStatus === 'excellent' ? 'default' : 'secondary'}
              className="mt-2 text-xs"
            >
              {handleTimeStatus === 'excellent' ? 'On Target' : 
               handleTimeStatus === 'good' ? 'Close to Target' : 'Needs Improvement'}
            </Badge>
          </div>

          {/* First Call Resolution */}
          <div className="bg-white border rounded-lg p-4">
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center space-x-2">
                <CheckCircle className="w-5 h-5 text-green-600" />
                <span className="text-sm font-medium">First Call Resolution</span>
              </div>
              {React.createElement(getTrendIcon(metrics.trends.fcr_trend), {
                className: `w-4 h-4 ${getTrendColor(metrics.trends.fcr_trend)}`
              })}
            </div>
            <div className="flex items-baseline justify-between">
              <p className={`text-2xl font-bold ${getStatusColor(fcrStatus)}`}>
                {metrics.team_performance.first_call_resolution.toFixed(1)}%
              </p>
              <p className="text-xs text-gray-500">
                Target: {metrics.targets.fcr_target}%
              </p>
            </div>
            <Badge 
              variant={fcrStatus === 'excellent' ? 'default' : 'secondary'}
              className="mt-2 text-xs"
            >
              {fcrStatus === 'excellent' ? 'Exceeding Target' : 
               fcrStatus === 'good' ? 'Meeting Target' : 'Below Target'}
            </Badge>
          </div>

          {/* Customer Satisfaction */}
          <div className="bg-white border rounded-lg p-4">
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center space-x-2">
                <Star className="w-5 h-5 text-yellow-600" />
                <span className="text-sm font-medium">Customer Satisfaction</span>
              </div>
              {React.createElement(getTrendIcon(metrics.trends.csat_trend), {
                className: `w-4 h-4 ${getTrendColor(metrics.trends.csat_trend)}`
              })}
            </div>
            <div className="flex items-baseline justify-between">
              <p className={`text-2xl font-bold ${getStatusColor(csatStatus)}`}>
                {metrics.team_performance.customer_satisfaction.toFixed(1)}
              </p>
              <p className="text-xs text-gray-500">
                Target: {metrics.targets.csat_target}
              </p>
            </div>
            <Badge 
              variant={csatStatus === 'excellent' ? 'default' : 'secondary'}
              className="mt-2 text-xs"
            >
              {csatStatus === 'excellent' ? 'Excellent' : 
               csatStatus === 'good' ? 'Good' : 'Needs Focus'}
            </Badge>
          </div>

          {/* Quality Score */}
          <div className="bg-white border rounded-lg p-4">
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center space-x-2">
                <Target className="w-5 h-5 text-purple-600" />
                <span className="text-sm font-medium">Quality Score</span>
              </div>
              {React.createElement(getTrendIcon(metrics.trends.quality_trend), {
                className: `w-4 h-4 ${getTrendColor(metrics.trends.quality_trend)}`
              })}
            </div>
            <div className="flex items-baseline justify-between">
              <p className={`text-2xl font-bold ${getStatusColor(qualityStatus)}`}>
                {metrics.team_performance.quality_score.toFixed(1)}%
              </p>
              <p className="text-xs text-gray-500">
                Target: {metrics.targets.quality_target}%
              </p>
            </div>
            <Badge 
              variant={qualityStatus === 'excellent' ? 'default' : 'secondary'}
              className="mt-2 text-xs"
            >
              {qualityStatus === 'excellent' ? 'High Quality' : 
               qualityStatus === 'good' ? 'Good Quality' : 'Quality Focus Needed'}
            </Badge>
          </div>
        </div>

        {/* Schedule Adherence */}
        <div className="bg-white border rounded-lg p-4">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center space-x-2">
              <Activity className="w-5 h-5 text-indigo-600" />
              <span className="text-sm font-medium">Schedule Adherence</span>
            </div>
            <Badge variant="outline" className="text-xs">
              Team Average
            </Badge>
          </div>
          
          <div className="flex items-center justify-between">
            <div className="flex-1">
              <div className="flex justify-between text-sm mb-1">
                <span>Current: {metrics.team_performance.adherence_score.toFixed(1)}%</span>
                <span>Target: {metrics.targets.adherence_target}%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className={`h-2 rounded-full ${
                    metrics.team_performance.adherence_score >= metrics.targets.adherence_target 
                      ? 'bg-green-500' 
                      : metrics.team_performance.adherence_score >= metrics.targets.adherence_target * 0.9
                      ? 'bg-yellow-500'
                      : 'bg-red-500'
                  }`}
                  style={{ 
                    width: `${Math.min(metrics.team_performance.adherence_score, 100)}%` 
                  }}
                />
              </div>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}