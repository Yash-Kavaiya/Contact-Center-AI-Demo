'use client';

import React, { useState } from 'react';
import { useInteraction } from '@/contexts/InteractionContext';
import InteractionTabs from './InteractionTabs';
import ChannelInterface from './ChannelInterface';
import AIAssistantPanel from './AIAssistantPanel';
import CustomerContextSidebar from './CustomerContextSidebar';
import AgentStatusBar from './AgentStatusBar';
import { Phone, Mail, MessageCircle, Video, Users } from 'lucide-react';

export default function AgentDesktop() {
  const { state } = useInteraction();
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  return (
    <div className="h-full flex flex-col bg-white">
      {/* Top Status Bar */}
      <AgentStatusBar />
      
      {/* Main Content Area */}
      <div className="flex-1 flex overflow-hidden">
        {/* Left Panel - Interaction Tabs and Channel Interface */}
        <div className="flex-1 flex flex-col min-w-0">
          {/* Interaction Tabs */}
          <InteractionTabs />
          
          {/* Channel Interface */}
          <div className="flex-1 bg-white border-r border-gray-200">
            {state.selectedInteraction ? (
              <ChannelInterface interaction={state.selectedInteraction} />
            ) : (
              <EmptyState />
            )}
          </div>
        </div>
        
        {/* Center Panel - AI Assistant */}
        <div className="w-80 border-r border-gray-200 bg-gray-50">
          <AIAssistantPanel />
        </div>
        
        {/* Right Panel - Customer Context */}
        <div className={`transition-all duration-300 ${
          sidebarCollapsed ? 'w-12' : 'w-80'
        } bg-white border-l border-gray-200`}>
          <CustomerContextSidebar 
            collapsed={sidebarCollapsed}
            onToggleCollapse={() => setSidebarCollapsed(!sidebarCollapsed)}
          />
        </div>
      </div>
    </div>
  );
}

function EmptyState() {
  return (
    <div className="h-full flex items-center justify-center bg-gray-50">
      <div className="text-center">
        <div className="flex justify-center space-x-4 mb-6">
          <div className="p-3 bg-blue-100 rounded-lg">
            <Phone className="h-6 w-6 text-blue-600" />
          </div>
          <div className="p-3 bg-green-100 rounded-lg">
            <Mail className="h-6 w-6 text-green-600" />
          </div>
          <div className="p-3 bg-purple-100 rounded-lg">
            <MessageCircle className="h-6 w-6 text-purple-600" />
          </div>
          <div className="p-3 bg-orange-100 rounded-lg">
            <Video className="h-6 w-6 text-orange-600" />
          </div>
          <div className="p-3 bg-pink-100 rounded-lg">
            <Users className="h-6 w-6 text-pink-600" />
          </div>
        </div>
        <h3 className="text-lg font-medium text-gray-900 mb-2">
          Ready for Interactions
        </h3>
        <p className="text-gray-500 max-w-sm">
          Your unified omnichannel workspace is ready. 
          Incoming interactions will appear here across all channels.
        </p>
      </div>
    </div>
  );
}