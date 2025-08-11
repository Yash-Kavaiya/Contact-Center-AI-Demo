'use client';

import React, { useState, useMemo } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { 
  Search, 
  Filter, 
  MessageCircle, 
  Phone, 
  Video, 
  Mail,
  Clock,
  TrendingUp,
  TrendingDown,
  AlertTriangle,
  CheckCircle,
  Pause,
  Coffee
} from 'lucide-react';

interface AgentStatus {
  agent_id: string;
  name: string;
  status: 'available' | 'busy' | 'break' | 'offline' | 'training';
  current_interactions: number;
  max_capacity: number;
  skills: string[];
  current_channel?: 'voice' | 'chat' | 'email' | 'video' | 'messaging';
  interaction_start_time?: string;
  break_end_time?: string;
  performance_score: number;
  today_stats: {
    interactions_handled: number;
    avg_handle_time: number;
    customer_satisfaction: number;
    first_call_resolution: number;
  };
  alerts: Array<{
    type: 'performance' | 'compliance' | 'coaching';
    severity: 'low' | 'medium' | 'high';
    message: string;
  }>;
}

interface AgentMonitoringGridProps {
  agents: AgentStatus[];
  isLoading: boolean;
  onAgentSelect: (agentId: string) => void;
  onCoachingRequest: (agentId: string) => void;
}

const statusConfig = {
  available: { 
    color: 'bg-green-500', 
    textColor: 'text-green-700', 
    bgColor: 'bg-green-50',
    icon: CheckCircle,
    label: 'Available'
  },
  busy: { 
    color: 'bg-red-500', 
    textColor: 'text-red-700', 
    bgColor: 'bg-red-50',
    icon: MessageCircle,
    label: 'Busy'
  },
  break: { 
    color: 'bg-yellow-500', 
    textColor: 'text-yellow-700', 
    bgColor: 'bg-yellow-50',
    icon: Coffee,
    label: 'On Break'
  },
  offline: { 
    color: 'bg-gray-500', 
    textColor: 'text-gray-700', 
    bgColor: 'bg-gray-50',
    icon: Pause,
    label: 'Offline'
  },
  training: { 
    color: 'bg-blue-500', 
    textColor: 'text-blue-700', 
    bgColor: 'bg-blue-50',
    icon: Clock,
    label: 'Training'
  }
};

const channelIcons = {
  voice: Phone,
  chat: MessageCircle,
  email: Mail,
  video: Video,
  messaging: MessageCircle
};

export default function AgentMonitoringGrid({ 
  agents, 
  isLoading, 
  onAgentSelect, 
  onCoachingRequest 
}: AgentMonitoringGridProps) {
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [skillFilter, setSkillFilter] = useState<string>('all');
  const [sortBy, setSortBy] = useState<'name' | 'performance' | 'interactions'>('name');

  // Get unique skills for filter dropdown
  const availableSkills = useMemo(() => {
    const skills = new Set<string>();
    agents.forEach(agent => {
      agent.skills.forEach(skill => skills.add(skill));
    });
    return Array.from(skills).sort();
  }, [agents]);

  // Filter and sort agents
  const filteredAndSortedAgents = useMemo(() => {
    let filtered = agents.filter(agent => {
      const matchesSearch = agent.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                           agent.agent_id.toLowerCase().includes(searchTerm.toLowerCase());
      const matchesStatus = statusFilter === 'all' || agent.status === statusFilter;
      const matchesSkill = skillFilter === 'all' || agent.skills.includes(skillFilter);
      
      return matchesSearch && matchesStatus && matchesSkill;
    });

    // Sort agents
    filtered.sort((a, b) => {
      switch (sortBy) {
        case 'performance':
          return b.performance_score - a.performance_score;
        case 'interactions':
          return b.today_stats.interactions_handled - a.today_stats.interactions_handled;
        case 'name':
        default:
          return a.name.localeCompare(b.name);
      }
    });

    return filtered;
  }, [agents, searchTerm, statusFilter, skillFilter, sortBy]);

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const getTimeInCurrentState = (agent: AgentStatus) => {
    if (agent.status === 'busy' && agent.interaction_start_time) {
      const start = new Date(agent.interaction_start_time);
      const now = new Date();
      return Math.floor((now.getTime() - start.getTime()) / 1000);
    }
    return 0;
  };

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Agent Monitoring</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {[...Array(8)].map((_, i) => (
              <div key={i} className="animate-pulse">
                <div className="bg-gray-200 rounded-lg h-48"></div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle>Agent Monitoring ({filteredAndSortedAgents.length} agents)</CardTitle>
          
          {/* Controls */}
          <div className="flex items-center space-x-4">
            {/* Search */}
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
              <Input
                placeholder="Search agents..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-10 w-64"
              />
            </div>

            {/* Status Filter */}
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="border border-gray-300 rounded px-3 py-2 text-sm"
            >
              <option value="all">All Status</option>
              <option value="available">Available</option>
              <option value="busy">Busy</option>
              <option value="break">On Break</option>
              <option value="offline">Offline</option>
              <option value="training">Training</option>
            </select>

            {/* Skill Filter */}
            <select
              value={skillFilter}
              onChange={(e) => setSkillFilter(e.target.value)}
              className="border border-gray-300 rounded px-3 py-2 text-sm"
            >
              <option value="all">All Skills</option>
              {availableSkills.map(skill => (
                <option key={skill} value={skill}>{skill}</option>
              ))}
            </select>

            {/* Sort */}
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as any)}
              className="border border-gray-300 rounded px-3 py-2 text-sm"
            >
              <option value="name">Sort by Name</option>
              <option value="performance">Sort by Performance</option>
              <option value="interactions">Sort by Interactions</option>
            </select>
          </div>
        </div>
      </CardHeader>
      
      <CardContent>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {filteredAndSortedAgents.map((agent) => {
            const statusInfo = statusConfig[agent.status];
            const StatusIcon = statusInfo.icon;
            const ChannelIcon = agent.current_channel ? channelIcons[agent.current_channel] : null;
            const timeInState = getTimeInCurrentState(agent);
            const hasAlerts = agent.alerts.length > 0;
            const highPriorityAlerts = agent.alerts.filter(alert => alert.severity === 'high').length;

            return (
              <Card 
                key={agent.agent_id} 
                className={`cursor-pointer transition-all hover:shadow-lg border-l-4 ${
                  hasAlerts ? 'border-l-red-500' : 'border-l-transparent'
                }`}
                onClick={() => onAgentSelect(agent.agent_id)}
              >
                <CardContent className="p-4">
                  {/* Header */}
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center space-x-2">
                      <div className={`w-3 h-3 rounded-full ${statusInfo.color}`} />
                      <span className="font-medium text-sm">{agent.name}</span>
                    </div>
                    
                    {hasAlerts && (
                      <div className="flex items-center space-x-1">
                        <AlertTriangle className="w-4 h-4 text-red-500" />
                        {highPriorityAlerts > 0 && (
                          <span className="text-xs bg-red-500 text-white rounded-full px-1">
                            {highPriorityAlerts}
                          </span>
                        )}
                      </div>
                    )}
                  </div>

                  {/* Status */}
                  <div className={`flex items-center space-x-2 p-2 rounded ${statusInfo.bgColor} mb-3`}>
                    <StatusIcon className={`w-4 h-4 ${statusInfo.textColor}`} />
                    <span className={`text-sm font-medium ${statusInfo.textColor}`}>
                      {statusInfo.label}
                    </span>
                    {ChannelIcon && (
                      <ChannelIcon className={`w-4 h-4 ${statusInfo.textColor}`} />
                    )}
                  </div>

                  {/* Current Activity */}
                  {agent.status === 'busy' && (
                    <div className="mb-3">
                      <div className="flex items-center justify-between text-xs text-gray-600">
                        <span>Active: {formatTime(timeInState)}</span>
                        <span>{agent.current_interactions}/{agent.max_capacity}</span>
                      </div>
                    </div>
                  )}

                  {agent.status === 'break' && agent.break_end_time && (
                    <div className="mb-3">
                      <div className="text-xs text-gray-600">
                        Break ends: {new Date(agent.break_end_time).toLocaleTimeString()}
                      </div>
                    </div>
                  )}

                  {/* Performance Score */}
                  <div className="mb-3">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-gray-600">Performance</span>
                      <div className="flex items-center space-x-1">
                        {agent.performance_score >= 85 ? (
                          <TrendingUp className="w-3 h-3 text-green-500" />
                        ) : agent.performance_score < 70 ? (
                          <TrendingDown className="w-3 h-3 text-red-500" />
                        ) : null}
                        <span className={`font-medium ${
                          agent.performance_score >= 85 ? 'text-green-600' :
                          agent.performance_score < 70 ? 'text-red-600' : 'text-yellow-600'
                        }`}>
                          {agent.performance_score}%
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Today's Stats */}
                  <div className="space-y-1 mb-3">
                    <div className="flex justify-between text-xs">
                      <span className="text-gray-600">Interactions:</span>
                      <span className="font-medium">{agent.today_stats.interactions_handled}</span>
                    </div>
                    <div className="flex justify-between text-xs">
                      <span className="text-gray-600">Avg Handle:</span>
                      <span className="font-medium">{formatTime(agent.today_stats.avg_handle_time)}</span>
                    </div>
                    <div className="flex justify-between text-xs">
                      <span className="text-gray-600">CSAT:</span>
                      <span className="font-medium">{agent.today_stats.customer_satisfaction.toFixed(1)}</span>
                    </div>
                  </div>

                  {/* Skills */}
                  <div className="mb-3">
                    <div className="flex flex-wrap gap-1">
                      {agent.skills.slice(0, 3).map(skill => (
                        <Badge key={skill} variant="secondary" className="text-xs">
                          {skill}
                        </Badge>
                      ))}
                      {agent.skills.length > 3 && (
                        <Badge variant="outline" className="text-xs">
                          +{agent.skills.length - 3}
                        </Badge>
                      )}
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex space-x-2">
                    <Button 
                      size="sm" 
                      variant="outline" 
                      className="flex-1 text-xs"
                      onClick={(e) => {
                        e.stopPropagation();
                        onAgentSelect(agent.agent_id);
                      }}
                    >
                      Details
                    </Button>
                    {(hasAlerts || agent.performance_score < 75) && (
                      <Button 
                        size="sm" 
                        variant="outline" 
                        className="flex-1 text-xs text-orange-600 border-orange-300"
                        onClick={(e) => {
                          e.stopPropagation();
                          onCoachingRequest(agent.agent_id);
                        }}
                      >
                        Coach
                      </Button>
                    )}
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>

        {filteredAndSortedAgents.length === 0 && (
          <div className="text-center py-8 text-gray-500">
            <Filter className="w-12 h-12 mx-auto mb-4 text-gray-300" />
            <p>No agents match the current filters</p>
            <Button 
              variant="outline" 
              onClick={() => {
                setSearchTerm('');
                setStatusFilter('all');
                setSkillFilter('all');
              }}
              className="mt-2"
            >
              Clear Filters
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  );
}