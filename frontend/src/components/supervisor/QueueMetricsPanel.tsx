'use client';

import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { 
  Clock, 
  Users, 
  Phone, 
  MessageCircle, 
  Mail, 
  Video,
  TrendingUp,
  TrendingDown,
  AlertTriangle,
  CheckCircle
} from 'lucide-react';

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

interface QueueMetricsPanelProps {
  metrics: QueueMetrics;
  isLoading: boolean;
  lastUpdated: Date;
}

const channelConfig = {
  voice: { icon: Phone, label: 'Voice', color: 'text-blue-600' },
  chat: { icon: MessageCircle, label: 'Chat', color: 'text-green-600' },
  email: { icon: Mail, label: 'Email', color: 'text-purple-600' },
  video: { icon: Video, label: 'Video', color: 'text-red-600' }
};

export default function QueueMetricsPanel({ 
  metrics, 
  isLoading, 
  lastUpdated 
}: QueueMetricsPanelProps) {
  const formatTime = (seconds: number) => {
    if (seconds < 60) return `${seconds}s`;
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const getMetricStatus = (value: number, target: number, isLowerBetter: boolean = false) => {
    const threshold = isLowerBetter ? target * 1.1 : target * 0.9;
    if (isLowerBetter) {
      return value <= target ? 'good' : value <= threshold ? 'warning' : 'critical';
    } else {
      return value >= target ? 'good' : value >= threshold ? 'warning' : 'critical';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'good': return 'text-green-600';
      case 'warning': return 'text-yellow-600';
      case 'critical': return 'text-red-600';
      default: return 'text-gray-600';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'good': return CheckCircle;
      case 'warning': return AlertTriangle;
      case 'critical': return AlertTriangle;
      default: return Clock;
    }
  };

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Queue Metrics</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {[...Array(4)].map((_, i) => (
              <div key={i} className="animate-pulse">
                <div className="bg-gray-200 rounded h-16"></div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  const serviceLevelStatus = getMetricStatus(metrics.service_level, metrics.sla_targets.service_level_target);
  const avgWaitStatus = getMetricStatus(metrics.average_wait_time, metrics.sla_targets.avg_wait_target, true);
  const abandonmentStatus = getMetricStatus(metrics.abandonment_rate, metrics.sla_targets.abandonment_target, true);

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle>Queue Metrics</CardTitle>
          <div className="text-xs text-gray-500">
            Updated: {lastUpdated.toLocaleTimeString()}
          </div>
        </div>
      </CardHeader>
      
      <CardContent className="space-y-6">
        {/* Overall Metrics */}
        <div className="grid grid-cols-2 gap-4">
          {/* Total Waiting */}
          <div className="bg-gray-50 rounded-lg p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Total Waiting</p>
                <p className="text-2xl font-bold text-gray-900">{metrics.total_waiting}</p>
              </div>
              <Users className="w-8 h-8 text-gray-400" />
            </div>
          </div>

          {/* Longest Wait */}
          <div className="bg-gray-50 rounded-lg p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">Longest Wait</p>
                <p className="text-2xl font-bold text-gray-900">
                  {formatTime(metrics.longest_wait_time)}
                </p>
              </div>
              <Clock className="w-8 h-8 text-gray-400" />
            </div>
          </div>
        </div>

        {/* SLA Metrics */}
        <div className="space-y-3">
          <h4 className="font-medium text-gray-900">SLA Performance</h4>
          
          {/* Service Level */}
          <div className="flex items-center justify-between p-3 bg-white border rounded-lg">
            <div className="flex items-center space-x-3">
              {React.createElement(getStatusIcon(serviceLevelStatus), {
                className: `w-5 h-5 ${getStatusColor(serviceLevelStatus)}`
              })}
              <div>
                <p className="text-sm font-medium">Service Level</p>
                <p className="text-xs text-gray-500">
                  Target: {metrics.sla_targets.service_level_target}%
                </p>
              </div>
            </div>
            <div className="text-right">
              <p className={`text-lg font-bold ${getStatusColor(serviceLevelStatus)}`}>
                {metrics.service_level.toFixed(1)}%
              </p>
              {serviceLevelStatus === 'good' ? (
                <TrendingUp className="w-4 h-4 text-green-500 ml-auto" />
              ) : (
                <TrendingDown className="w-4 h-4 text-red-500 ml-auto" />
              )}
            </div>
          </div>

          {/* Average Wait Time */}
          <div className="flex items-center justify-between p-3 bg-white border rounded-lg">
            <div className="flex items-center space-x-3">
              {React.createElement(getStatusIcon(avgWaitStatus), {
                className: `w-5 h-5 ${getStatusColor(avgWaitStatus)}`
              })}
              <div>
                <p className="text-sm font-medium">Avg Wait Time</p>
                <p className="text-xs text-gray-500">
                  Target: {formatTime(metrics.sla_targets.avg_wait_target)}
                </p>
              </div>
            </div>
            <div className="text-right">
              <p className={`text-lg font-bold ${getStatusColor(avgWaitStatus)}`}>
                {formatTime(metrics.average_wait_time)}
              </p>
              {avgWaitStatus === 'good' ? (
                <TrendingUp className="w-4 h-4 text-green-500 ml-auto" />
              ) : (
                <TrendingDown className="w-4 h-4 text-red-500 ml-auto" />
              )}
            </div>
          </div>

          {/* Abandonment Rate */}
          <div className="flex items-center justify-between p-3 bg-white border rounded-lg">
            <div className="flex items-center space-x-3">
              {React.createElement(getStatusIcon(abandonmentStatus), {
                className: `w-5 h-5 ${getStatusColor(abandonmentStatus)}`
              })}
              <div>
                <p className="text-sm font-medium">Abandonment Rate</p>
                <p className="text-xs text-gray-500">
                  Target: {metrics.sla_targets.abandonment_target.toFixed(1)}%
                </p>
              </div>
            </div>
            <div className="text-right">
              <p className={`text-lg font-bold ${getStatusColor(abandonmentStatus)}`}>
                {metrics.abandonment_rate.toFixed(1)}%
              </p>
              {abandonmentStatus === 'good' ? (
                <TrendingUp className="w-4 h-4 text-green-500 ml-auto" />
              ) : (
                <TrendingDown className="w-4 h-4 text-red-500 ml-auto" />
              )}
            </div>
          </div>
        </div>

        {/* Channel Breakdown */}
        <div className="space-y-3">
          <h4 className="font-medium text-gray-900">Channel Breakdown</h4>
          
          <div className="grid grid-cols-1 gap-3">
            {Object.entries(metrics.channels).map(([channel, data]) => {
              const config = channelConfig[channel as keyof typeof channelConfig];
              const ChannelIcon = config.icon;
              const totalAgents = data.agents_available + data.agents_busy;
              const utilization = totalAgents > 0 ? (data.agents_busy / totalAgents) * 100 : 0;
              
              return (
                <div key={channel} className="flex items-center justify-between p-3 bg-white border rounded-lg">
                  <div className="flex items-center space-x-3">
                    <ChannelIcon className={`w-5 h-5 ${config.color}`} />
                    <div>
                      <p className="text-sm font-medium">{config.label}</p>
                      <div className="flex items-center space-x-2 text-xs text-gray-500">
                        <span>{data.waiting} waiting</span>
                        <span>•</span>
                        <span>{formatTime(data.avg_wait)} avg</span>
                      </div>
                    </div>
                  </div>
                  
                  <div className="text-right">
                    <div className="flex items-center space-x-2">
                      <Badge variant="outline" className="text-xs">
                        {data.agents_available} avail
                      </Badge>
                      <Badge variant="secondary" className="text-xs">
                        {data.agents_busy} busy
                      </Badge>
                    </div>
                    <p className="text-xs text-gray-500 mt-1">
                      {utilization.toFixed(0)}% utilization
                    </p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}