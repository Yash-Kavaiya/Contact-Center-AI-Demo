'use client';

import React, { useState } from 'react';
import { useInteraction } from '@/contexts/InteractionContext';
import { User, Clock, Phone, MessageCircle, Mail, Video, Settings, LogOut, ChevronDown } from 'lucide-react';

export default function AgentStatusBar() {
  const { state } = useInteraction();
  const [agentStatus, setAgentStatus] = useState<'available' | 'busy' | 'away' | 'offline'>('available');
  const [showStatusMenu, setShowStatusMenu] = useState(false);

  const statusColors = {
    available: 'bg-green-500',
    busy: 'bg-red-500',
    away: 'bg-yellow-500',
    offline: 'bg-gray-500'
  };

  const statusLabels = {
    available: 'Available',
    busy: 'Busy',
    away: 'Away',
    offline: 'Offline'
  };

  const getChannelStats = () => {
    const stats = {
      voice: 0,
      chat: 0,
      email: 0,
      video: 0,
      messaging: 0
    };

    state.activeInteractions.forEach(interaction => {
      stats[interaction.channel]++;
    });

    return stats;
  };

  const channelStats = getChannelStats();

  return (
    <div className="h-16 bg-white border-b border-gray-200 flex items-center justify-between px-6">
      {/* Left Section - Agent Info */}
      <div className="flex items-center space-x-4">
        <div className="flex items-center space-x-3">
          <div className="relative">
            <div className="w-10 h-10 bg-blue-600 rounded-full flex items-center justify-center">
              <User className="h-5 w-5 text-white" />
            </div>
            <div className={`absolute -bottom-1 -right-1 w-4 h-4 ${statusColors[agentStatus]} rounded-full border-2 border-white`}></div>
          </div>
          
          <div>
            <h2 className="font-medium text-gray-900">Agent Smith</h2>
            <div className="relative">
              <button
                onClick={() => setShowStatusMenu(!showStatusMenu)}
                className="flex items-center space-x-1 text-sm text-gray-600 hover:text-gray-900 transition-colors"
              >
                <span>{statusLabels[agentStatus]}</span>
                <ChevronDown className="h-3 w-3" />
              </button>
              
              {showStatusMenu && (
                <div className="absolute top-full left-0 mt-1 w-32 bg-white border border-gray-200 rounded-lg shadow-lg z-10">
                  {Object.entries(statusLabels).map(([status, label]) => (
                    <button
                      key={status}
                      onClick={() => {
                        setAgentStatus(status as 'available' | 'busy' | 'away' | 'offline');
                        setShowStatusMenu(false);
                      }}
                      className="w-full px-3 py-2 text-left text-sm hover:bg-gray-50 flex items-center space-x-2"
                    >
                      <div className={`w-2 h-2 ${statusColors[status as keyof typeof statusColors]} rounded-full`}></div>
                      <span>{label}</span>
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Center Section - Channel Statistics */}
      <div className="flex items-center space-x-6">
        <div className="flex items-center space-x-1">
          <Phone className="h-4 w-4 text-blue-600" />
          <span className="text-sm font-medium text-gray-900">{channelStats.voice}</span>
        </div>
        
        <div className="flex items-center space-x-1">
          <MessageCircle className="h-4 w-4 text-purple-600" />
          <span className="text-sm font-medium text-gray-900">{channelStats.chat}</span>
        </div>
        
        <div className="flex items-center space-x-1">
          <Mail className="h-4 w-4 text-green-600" />
          <span className="text-sm font-medium text-gray-900">{channelStats.email}</span>
        </div>
        
        <div className="flex items-center space-x-1">
          <Video className="h-4 w-4 text-orange-600" />
          <span className="text-sm font-medium text-gray-900">{channelStats.video}</span>
        </div>
        
        <div className="w-px h-6 bg-gray-300"></div>
        
        <div className="flex items-center space-x-2">
          <Clock className="h-4 w-4 text-gray-500" />
          <span className="text-sm text-gray-600">
            {new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
          </span>
        </div>
      </div>

      {/* Right Section - Actions */}
      <div className="flex items-center space-x-2">
        <div className="flex items-center space-x-1 px-3 py-1 bg-blue-50 rounded-full">
          <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
          <span className="text-sm font-medium text-blue-700">
            {state.activeInteractions.length} Active
          </span>
        </div>
        
        <button className="p-2 hover:bg-gray-100 rounded-full transition-colors" title="Settings">
          <Settings className="h-4 w-4 text-gray-600" />
        </button>
        
        <button className="p-2 hover:bg-gray-100 rounded-full transition-colors" title="Logout">
          <LogOut className="h-4 w-4 text-gray-600" />
        </button>
      </div>
    </div>
  );
}