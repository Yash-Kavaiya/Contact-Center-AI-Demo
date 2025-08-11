'use client';

import React from 'react';
import { useInteraction } from '@/contexts/InteractionContext';
import { Phone, Mail, MessageCircle, Video, Users, X } from 'lucide-react';

const channelIcons = {
  voice: Phone,
  email: Mail,
  chat: MessageCircle,
  video: Video,
  messaging: Users,
};

const channelColors = {
  voice: 'bg-blue-100 text-blue-600',
  email: 'bg-green-100 text-green-600',
  chat: 'bg-purple-100 text-purple-600',
  video: 'bg-orange-100 text-orange-600',
  messaging: 'bg-pink-100 text-pink-600',
};

export default function InteractionTabs() {
  const { state, dispatch } = useInteraction();

  const handleSelectInteraction = (interactionId: string) => {
    dispatch({ type: 'SELECT_INTERACTION', payload: interactionId });
  };

  const handleCloseInteraction = (interactionId: string, event: React.MouseEvent) => {
    event.stopPropagation();
    dispatch({ type: 'REMOVE_INTERACTION', payload: interactionId });
  };

  if (state.activeInteractions.length === 0) {
    return (
      <div className="h-12 bg-gray-100 border-b border-gray-200 flex items-center px-4">
        <span className="text-sm text-gray-500">No active interactions</span>
      </div>
    );
  }

  return (
    <div className="h-12 bg-white border-b border-gray-200 flex items-center overflow-x-auto">
      <div className="flex space-x-1 px-2">
        {state.activeInteractions.map((interaction) => {
          const Icon = channelIcons[interaction.channel];
          const isSelected = state.selectedInteraction?.id === interaction.id;
          const customer = state.customers[interaction.customerId];
          
          return (
            <div
              key={interaction.id}
              onClick={() => handleSelectInteraction(interaction.id)}
              className={`
                flex items-center space-x-2 px-3 py-2 rounded-t-lg cursor-pointer
                transition-colors duration-200 min-w-0 max-w-48
                ${isSelected 
                  ? 'bg-white border-t-2 border-l border-r border-blue-500 border-b-white -mb-px' 
                  : 'bg-gray-50 hover:bg-gray-100 border border-gray-200'
                }
              `}
            >
              <div className={`p-1 rounded ${channelColors[interaction.channel]}`}>
                <Icon className="h-3 w-3" />
              </div>
              
              <div className="flex-1 min-w-0">
                <div className="text-xs font-medium text-gray-900 truncate">
                  {customer?.name || `Customer ${interaction.customerId.slice(-4)}`}
                </div>
                <div className="text-xs text-gray-500 capitalize">
                  {interaction.channel}
                </div>
              </div>
              
              <div className="flex items-center space-x-1">
                {interaction.status === 'hold' && (
                  <div className="w-2 h-2 bg-yellow-400 rounded-full"></div>
                )}
                {interaction.status === 'active' && (
                  <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                )}
                
                <button
                  onClick={(e) => handleCloseInteraction(interaction.id, e)}
                  className="p-1 hover:bg-gray-200 rounded transition-colors"
                  aria-label="Close interaction"
                >
                  <X className="h-3 w-3 text-gray-400" />
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}