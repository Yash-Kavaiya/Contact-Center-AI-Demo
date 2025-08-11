'use client';

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import AgentMonitoringGrid from './AgentMonitoringGrid';
import QueueMetricsPanel from './QueueMetricsPanel';
import PerformanceOverview from './PerformanceOverview';
import AlertsPanel from './AlertsPanel';
import CoachingPanel from './CoachingPanel';
import { useWebSocket } from '@/hooks/useWebSocket';
import { useSupervisorData } from '@/hooks/useSupervisorData';

interface SupervisorDashboardProps {
  supervisorId?: string;
}

export default function SupervisorDashboard({ supervisorId = 'supervisor_001' }: SupervisorDashboardProps) {
  const [activeTab, setActiveTab] = useState('monitoring');
  const [refreshInterval, setRefreshInterval] = useState(5000); // 5 seconds
  
  // WebSocket connection for real-time updates
  const { isConnected, lastMessage, sendMessage } = useWebSocket({
    url: `ws://localhost:8000/ws/supervisor/${supervisorId}`,
    clientType: 'supervisor',
    autoConnect: true,
    reconnectAttempts: 5,
    reconnectInterval: 3000
  });

  // Supervisor data hook for API calls and state management
  const {
    agentStatuses,
    queueMetrics,
    performanceMetrics,
    alerts,
    coachingRecommendations,
    isLoading,
    error,
    refreshData
  } = useSupervisorData(supervisorId, refreshInterval);

  // Handle WebSocket messages for real-time updates
  useEffect(() => {
    if (lastMessage) {
      const message = JSON.parse(lastMessage.data);
      
      switch (message.type) {
        case 'agent_status_changed':
        case 'interaction_created':
        case 'interaction_updated':
        case 'queue_metrics_updated':
          // Trigger data refresh for real-time updates
          refreshData();
          break;
        case 'system_alert':
        case 'coaching_alert':
          // Handle alerts in real-time
          console.log('Real-time alert received:', message);
          break;
        default:
          console.log('Unhandled WebSocket message:', message);
      }
    }
  }, [lastMessage, refreshData]);

  // Subscribe to relevant topics on connection
  useEffect(() => {
    if (isConnected && sendMessage) {
      sendMessage({
        type: 'subscribe',
        topics: [
          'agent_status_updates',
          'queue_metrics',
          'performance_alerts',
          'coaching_alerts',
          'system_notifications'
        ]
      });
    }
  }, [isConnected, sendMessage]);

  if (error) {
    return (
      <div className="flex items-center justify-center h-screen">
        <Card className="w-96">
          <CardHeader>
            <CardTitle className="text-red-600">Dashboard Error</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-gray-600 mb-4">{error}</p>
            <button 
              onClick={refreshData}
              className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
            >
              Retry
            </button>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Supervisor Dashboard</h1>
              <p className="text-gray-600 mt-1">Real-time agent monitoring and AI-powered coaching</p>
            </div>
            
            {/* Connection Status */}
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <div className={`w-3 h-3 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`} />
                <span className="text-sm text-gray-600">
                  {isConnected ? 'Connected' : 'Disconnected'}
                </span>
              </div>
              
              {/* Refresh Controls */}
              <select 
                value={refreshInterval}
                onChange={(e) => setRefreshInterval(Number(e.target.value))}
                className="text-sm border border-gray-300 rounded px-2 py-1"
              >
                <option value={1000}>1s refresh</option>
                <option value={5000}>5s refresh</option>
                <option value={10000}>10s refresh</option>
                <option value={30000}>30s refresh</option>
              </select>
            </div>
          </div>
        </div>

        {/* Main Dashboard Content */}
        <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="monitoring">Agent Monitoring</TabsTrigger>
            <TabsTrigger value="performance">Performance</TabsTrigger>
            <TabsTrigger value="alerts">Alerts & Coaching</TabsTrigger>
            <TabsTrigger value="analytics">Analytics</TabsTrigger>
          </TabsList>

          {/* Agent Monitoring Tab */}
          <TabsContent value="monitoring" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              {/* Queue Metrics - Top Priority */}
              <div className="lg:col-span-1">
                <QueueMetricsPanel 
                  metrics={queueMetrics}
                  isLoading={isLoading}
                  lastUpdated={new Date()}
                />
              </div>
              
              {/* Performance Overview */}
              <div className="lg:col-span-2">
                <PerformanceOverview 
                  metrics={performanceMetrics}
                  isLoading={isLoading}
                />
              </div>
            </div>

            {/* Agent Grid - Full Width */}
            <AgentMonitoringGrid 
              agents={agentStatuses}
              isLoading={isLoading}
              onAgentSelect={(agentId) => {
                // Handle agent selection for detailed view
                console.log('Selected agent:', agentId);
              }}
              onCoachingRequest={(agentId) => {
                // Handle coaching request
                setActiveTab('alerts');
              }}
            />
          </TabsContent>

          {/* Performance Tab */}
          <TabsContent value="performance" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <Card>
                <CardHeader>
                  <CardTitle>Team Performance Trends</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-gray-600">Performance analytics and trends will be displayed here.</p>
                </CardContent>
              </Card>
              
              <Card>
                <CardHeader>
                  <CardTitle>Individual Agent Performance</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-gray-600">Individual agent performance metrics will be displayed here.</p>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          {/* Alerts & Coaching Tab */}
          <TabsContent value="alerts" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <AlertsPanel 
                alerts={alerts}
                isLoading={isLoading}
                onAlertAction={(alertId, action) => {
                  console.log('Alert action:', alertId, action);
                }}
              />
              
              <CoachingPanel 
                recommendations={coachingRecommendations}
                isLoading={isLoading}
                onCoachingAction={(recommendationId, action) => {
                  console.log('Coaching action:', recommendationId, action);
                }}
              />
            </div>
          </TabsContent>

          {/* Analytics Tab */}
          <TabsContent value="analytics" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Advanced Analytics</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-gray-600">Advanced analytics and reporting will be implemented here.</p>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}