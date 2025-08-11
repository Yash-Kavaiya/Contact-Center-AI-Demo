'use client';

import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { 
  AlertTriangle, 
  AlertCircle, 
  Info, 
  Clock, 
  User, 
  TrendingDown,
  Shield,
  Target,
  X,
  Check,
  Eye
} from 'lucide-react';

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

interface AlertsPanelProps {
  alerts: Alert[];
  isLoading: boolean;
  onAlertAction: (alertId: string, action: 'acknowledge' | 'resolve' | 'view') => void;
}

const alertTypeConfig = {
  performance: { 
    icon: TrendingDown, 
    color: 'text-red-600', 
    bgColor: 'bg-red-50',
    label: 'Performance'
  },
  compliance: { 
    icon: Shield, 
    color: 'text-purple-600', 
    bgColor: 'bg-purple-50',
    label: 'Compliance'
  },
  system: { 
    icon: AlertCircle, 
    color: 'text-blue-600', 
    bgColor: 'bg-blue-50',
    label: 'System'
  },
  quality: { 
    icon: Target, 
    color: 'text-orange-600', 
    bgColor: 'bg-orange-50',
    label: 'Quality'
  }
};

const severityConfig = {
  low: { 
    icon: Info, 
    color: 'text-blue-500', 
    bgColor: 'bg-blue-100',
    label: 'Low'
  },
  medium: { 
    icon: AlertTriangle, 
    color: 'text-yellow-500', 
    bgColor: 'bg-yellow-100',
    label: 'Medium'
  },
  high: { 
    icon: AlertTriangle, 
    color: 'text-orange-500', 
    bgColor: 'bg-orange-100',
    label: 'High'
  },
  critical: { 
    icon: AlertCircle, 
    color: 'text-red-500', 
    bgColor: 'bg-red-100',
    label: 'Critical'
  }
};

export default function AlertsPanel({ 
  alerts, 
  isLoading, 
  onAlertAction 
}: AlertsPanelProps) {
  const [filter, setFilter] = useState<'all' | 'active' | 'acknowledged'>('active');
  const [typeFilter, setTypeFilter] = useState<string>('all');

  const filteredAlerts = alerts.filter(alert => {
    const statusMatch = filter === 'all' || alert.status === filter;
    const typeMatch = typeFilter === 'all' || alert.type === typeFilter;
    return statusMatch && typeMatch;
  });

  const getTimeAgo = (timestamp: string) => {
    const now = new Date();
    const alertTime = new Date(timestamp);
    const diffMs = now.getTime() - alertTime.getTime();
    const diffMins = Math.floor(diffMs / (1000 * 60));
    
    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    const diffHours = Math.floor(diffMins / 60);
    if (diffHours < 24) return `${diffHours}h ago`;
    const diffDays = Math.floor(diffHours / 24);
    return `${diffDays}d ago`;
  };

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Active Alerts</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {[...Array(3)].map((_, i) => (
              <div key={i} className="animate-pulse">
                <div className="bg-gray-200 rounded h-20"></div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  const criticalAlerts = filteredAlerts.filter(alert => alert.severity === 'critical').length;
  const highAlerts = filteredAlerts.filter(alert => alert.severity === 'high').length;

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <CardTitle>Active Alerts</CardTitle>
            {criticalAlerts > 0 && (
              <Badge variant="destructive" className="text-xs">
                {criticalAlerts} Critical
              </Badge>
            )}
            {highAlerts > 0 && (
              <Badge variant="secondary" className="text-xs bg-orange-100 text-orange-700">
                {highAlerts} High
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
              <option value="active">Active</option>
              <option value="acknowledged">Acknowledged</option>
            </select>
            
            <select
              value={typeFilter}
              onChange={(e) => setTypeFilter(e.target.value)}
              className="text-xs border border-gray-300 rounded px-2 py-1"
            >
              <option value="all">All Types</option>
              <option value="performance">Performance</option>
              <option value="compliance">Compliance</option>
              <option value="system">System</option>
              <option value="quality">Quality</option>
            </select>
          </div>
        </div>
      </CardHeader>
      
      <CardContent>
        {filteredAlerts.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <Check className="w-12 h-12 mx-auto mb-4 text-green-300" />
            <p>No alerts matching current filters</p>
            <p className="text-sm">All systems operating normally</p>
          </div>
        ) : (
          <div className="space-y-3 max-h-96 overflow-y-auto">
            {filteredAlerts.map((alert) => {
              const typeConfig = alertTypeConfig[alert.type];
              const severityConfig = severityConfig[alert.severity];
              const TypeIcon = typeConfig.icon;
              const SeverityIcon = severityConfig.icon;

              return (
                <div 
                  key={alert.id} 
                  className={`border rounded-lg p-4 ${
                    alert.severity === 'critical' ? 'border-red-300 bg-red-50' :
                    alert.severity === 'high' ? 'border-orange-300 bg-orange-50' :
                    'border-gray-200 bg-white'
                  }`}
                >
                  {/* Alert Header */}
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-start space-x-3">
                      <div className={`p-2 rounded-full ${typeConfig.bgColor}`}>
                        <TypeIcon className={`w-4 h-4 ${typeConfig.color}`} />
                      </div>
                      
                      <div className="flex-1">
                        <div className="flex items-center space-x-2 mb-1">
                          <h4 className="font-medium text-gray-900">{alert.title}</h4>
                          <Badge 
                            variant="outline" 
                            className={`text-xs ${severityConfig.color}`}
                          >
                            {severityConfig.label}
                          </Badge>
                          <Badge variant="secondary" className="text-xs">
                            {typeConfig.label}
                          </Badge>
                        </div>
                        
                        <p className="text-sm text-gray-600 mb-2">{alert.description}</p>
                        
                        {/* Agent Info */}
                        {alert.agent_name && (
                          <div className="flex items-center space-x-1 text-xs text-gray-500 mb-2">
                            <User className="w-3 h-3" />
                            <span>Agent: {alert.agent_name}</span>
                          </div>
                        )}
                        
                        {/* Metrics */}
                        {alert.metrics && (
                          <div className="text-xs text-gray-600 mb-2">
                            Current: {alert.metrics.current_value}{alert.metrics.unit} 
                            (Threshold: {alert.metrics.threshold}{alert.metrics.unit})
                          </div>
                        )}
                        
                        {/* Timestamp */}
                        <div className="flex items-center space-x-1 text-xs text-gray-500">
                          <Clock className="w-3 h-3" />
                          <span>{getTimeAgo(alert.timestamp)}</span>
                          <span>•</span>
                          <span className={`capitalize ${
                            alert.status === 'active' ? 'text-red-600' :
                            alert.status === 'acknowledged' ? 'text-yellow-600' :
                            'text-green-600'
                          }`}>
                            {alert.status}
                          </span>
                        </div>
                      </div>
                    </div>
                    
                    {/* Severity Indicator */}
                    <div className={`p-1 rounded ${severityConfig.bgColor}`}>
                      <SeverityIcon className={`w-4 h-4 ${severityConfig.color}`} />
                    </div>
                  </div>

                  {/* Recommended Actions */}
                  {alert.recommended_actions.length > 0 && (
                    <div className="mb-3">
                      <p className="text-xs font-medium text-gray-700 mb-1">Recommended Actions:</p>
                      <ul className="text-xs text-gray-600 space-y-1">
                        {alert.recommended_actions.slice(0, 2).map((action, index) => (
                          <li key={index} className="flex items-start space-x-1">
                            <span className="text-gray-400">•</span>
                            <span>{action}</span>
                          </li>
                        ))}
                        {alert.recommended_actions.length > 2 && (
                          <li className="text-gray-500 italic">
                            +{alert.recommended_actions.length - 2} more actions
                          </li>
                        )}
                      </ul>
                    </div>
                  )}

                  {/* Action Buttons */}
                  <div className="flex items-center space-x-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => onAlertAction(alert.id, 'view')}
                      className="text-xs"
                    >
                      <Eye className="w-3 h-3 mr-1" />
                      View Details
                    </Button>
                    
                    {alert.status === 'active' && (
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => onAlertAction(alert.id, 'acknowledge')}
                        className="text-xs text-yellow-600 border-yellow-300"
                      >
                        <Check className="w-3 h-3 mr-1" />
                        Acknowledge
                      </Button>
                    )}
                    
                    {alert.status !== 'resolved' && (
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => onAlertAction(alert.id, 'resolve')}
                        className="text-xs text-green-600 border-green-300"
                      >
                        <X className="w-3 h-3 mr-1" />
                        Resolve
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