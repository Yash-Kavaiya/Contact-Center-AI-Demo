'use client';

import React, { useEffect, useRef } from 'react';
import { useInteraction } from '@/contexts/InteractionContext';
import { useCustomerContext } from '@/hooks/useCustomerContext';
import { User, ChevronLeft, ChevronRight, Phone, Mail, Calendar, DollarSign, TrendingDown, Clock, MessageCircle, AlertTriangle, CheckCircle, Loader2 } from 'lucide-react';

interface CustomerContextSidebarProps {
  collapsed: boolean;
  onToggleCollapse: () => void;
}

export default function CustomerContextSidebar({ collapsed, onToggleCollapse }: CustomerContextSidebarProps) {
  const { state } = useInteraction();
  const customer = state.selectedInteraction ? state.customers[state.selectedInteraction.customerId] : null;

  // Use custom hook for customer context management
  const {
    contextData,
    interactionHistory,
    isLoadingContext,
    isLoadingHistory,
    hasMoreHistory,
    error,
    loadMoreHistory,
  } = useCustomerContext(customer?.id || null);
  
  // Refs for infinite scrolling
  const historyContainerRef = useRef<HTMLDivElement>(null);
  const loadingRef = useRef<HTMLDivElement>(null);

  // Intersection Observer for infinite scrolling
  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting && hasMoreHistory && !isLoadingHistory) {
          loadMoreHistory();
        }
      },
      { threshold: 0.1 }
    );

    if (loadingRef.current) {
      observer.observe(loadingRef.current);
    }

    return () => observer.disconnect();
  }, [loadMoreHistory, hasMoreHistory, isLoadingHistory]);

  // Helper function to format date
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffInHours = (now.getTime() - date.getTime()) / (1000 * 60 * 60);
    
    if (diffInHours < 24) {
      return `${Math.floor(diffInHours)}h ago`;
    } else if (diffInHours < 168) {
      return `${Math.floor(diffInHours / 24)}d ago`;
    } else {
      return date.toLocaleDateString();
    }
  };

  // Helper function to get channel icon
  const getChannelIcon = (channel: string) => {
    switch (channel.toLowerCase()) {
      case 'voice':
        return <Phone className="h-4 w-4" />;
      case 'email':
        return <Mail className="h-4 w-4" />;
      case 'chat':
      case 'messaging':
        return <MessageCircle className="h-4 w-4" />;
      default:
        return <MessageCircle className="h-4 w-4" />;
    }
  };

  // Helper function to get sentiment color
  const getSentimentColor = (sentiment: string) => {
    switch (sentiment.toLowerCase()) {
      case 'positive':
        return 'text-green-600 bg-green-50';
      case 'negative':
        return 'text-red-600 bg-red-50';
      case 'frustrated':
        return 'text-red-600 bg-red-50';
      default:
        return 'text-gray-600 bg-gray-50';
    }
  };

  if (collapsed) {
    return (
      <div className="h-full flex flex-col items-center py-4">
        <button
          onClick={onToggleCollapse}
          className="p-2 hover:bg-gray-100 rounded-full transition-colors"
        >
          <ChevronLeft className="h-4 w-4 text-gray-600" />
        </button>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <h3 className="font-medium text-gray-900">Customer Context</h3>
          <button
            onClick={onToggleCollapse}
            className="p-1 hover:bg-gray-100 rounded transition-colors"
          >
            <ChevronRight className="h-4 w-4 text-gray-600" />
          </button>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto" ref={historyContainerRef}>
        {error && (
          <div className="p-4 bg-red-50 border-l-4 border-red-400">
            <div className="flex">
              <AlertTriangle className="h-5 w-5 text-red-400" />
              <div className="ml-3">
                <p className="text-sm text-red-700">{error}</p>
              </div>
            </div>
          </div>
        )}

        {customer && contextData ? (
          <div className="p-4 space-y-6">
            {/* Customer Profile */}
            <div>
              <div className="flex items-center space-x-3 mb-4">
                <div className="w-12 h-12 bg-blue-600 rounded-full flex items-center justify-center">
                  <User className="h-6 w-6 text-white" />
                </div>
                <div>
                  <h4 className="font-medium text-gray-900">{contextData.customer_profile.name}</h4>
                  <p className="text-sm text-gray-600">
                    {contextData.risk_indicators.lifetime_value > 10000 ? 'Premium Customer' : 'Standard Customer'}
                  </p>
                </div>
              </div>
              
              <div className="space-y-2 text-sm">
                <div className="flex items-center space-x-2">
                  <Mail className="h-4 w-4 text-gray-400" />
                  <span className="text-gray-600">{contextData.customer_profile.email}</span>
                </div>
                <div className="flex items-center space-x-2">
                  <Phone className="h-4 w-4 text-gray-400" />
                  <span className="text-gray-600">{contextData.customer_profile.phone}</span>
                </div>
                <div className="flex items-center space-x-2">
                  <Calendar className="h-4 w-4 text-gray-400" />
                  <span className="text-gray-600">{contextData.customer_profile.timezone}</span>
                </div>
              </div>
            </div>

            {/* Customer Metrics */}
            <div>
              <h5 className="font-medium text-gray-900 mb-3">Key Metrics</h5>
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <DollarSign className="h-4 w-4 text-green-500" />
                    <span className="text-sm text-gray-600">Lifetime Value</span>
                  </div>
                  <span className="text-sm font-medium text-gray-900">
                    ${contextData.risk_indicators.lifetime_value.toLocaleString()}
                  </span>
                </div>
                
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <TrendingDown className="h-4 w-4 text-red-500" />
                    <span className="text-sm text-gray-600">Churn Risk</span>
                  </div>
                  <span className={`text-sm font-medium ${
                    contextData.risk_indicators.churn_risk > 0.7 ? 'text-red-600' : 
                    contextData.risk_indicators.churn_risk > 0.4 ? 'text-yellow-600' : 'text-green-600'
                  }`}>
                    {Math.round(contextData.risk_indicators.churn_risk * 100)}%
                  </span>
                </div>

                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <CheckCircle className="h-4 w-4 text-blue-500" />
                    <span className="text-sm text-gray-600">Resolution Rate</span>
                  </div>
                  <span className="text-sm font-medium text-gray-900">
                    {Math.round(contextData.interaction_stats.resolution_rate * 100)}%
                  </span>
                </div>
              </div>
            </div>

            {/* Emotional State */}
            <div>
              <h5 className="font-medium text-gray-900 mb-3">Emotional Profile</h5>
              <div className="space-y-2">
                <div className={`p-3 rounded-lg ${getSentimentColor(contextData.emotional_profile.current_state)}`}>
                  <span className="text-sm font-medium capitalize">{contextData.emotional_profile.current_state}</span>
                </div>
                <div className="text-xs text-gray-600 space-y-1">
                  <div>Patience: <span className="font-medium">{contextData.emotional_profile.patience_level}</span></div>
                  <div>Style: <span className="font-medium">{contextData.emotional_profile.communication_style}</span></div>
                </div>
              </div>
            </div>

            {/* Context Summary */}
            {contextData.context_info.context_summary && (
              <div>
                <h5 className="font-medium text-gray-900 mb-3">Context Summary</h5>
                <div className="p-3 bg-blue-50 rounded-lg">
                  <p className="text-sm text-blue-800">{contextData.context_info.context_summary}</p>
                </div>
              </div>
            )}

            {/* Interaction History */}
            <div>
              <h5 className="font-medium text-gray-900 mb-3">
                Interaction History ({contextData.interaction_stats.total_interactions_30d} in 30 days)
              </h5>
              <div className="space-y-3">
                {interactionHistory.map((interaction) => (
                  <div key={interaction.interaction_id} className="p-3 bg-gray-50 rounded-lg">
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center space-x-2">
                        {getChannelIcon(interaction.channel)}
                        <span className="text-sm font-medium text-gray-900 capitalize">
                          {interaction.channel}
                        </span>
                        {interaction.resolution.is_resolved && (
                          <CheckCircle className="h-3 w-3 text-green-500" />
                        )}
                      </div>
                      <span className="text-xs text-gray-500">
                        {formatDate(interaction.start_time)}
                      </span>
                    </div>
                    
                    <div className="flex items-center justify-between mb-1">
                      <span className={`text-xs px-2 py-1 rounded-full ${getSentimentColor(interaction.sentiment.emotional_state)}`}>
                        {interaction.sentiment.emotional_state}
                      </span>
                      {interaction.duration_minutes && (
                        <div className="flex items-center space-x-1 text-xs text-gray-500">
                          <Clock className="h-3 w-3" />
                          <span>{Math.round(interaction.duration_minutes)}m</span>
                        </div>
                      )}
                    </div>

                    {interaction.quality_scores.overall_score && (
                      <div className="text-xs text-gray-600">
                        Quality Score: <span className="font-medium">{Math.round(interaction.quality_scores.overall_score * 100)}%</span>
                      </div>
                    )}

                    {interaction.tags.length > 0 && (
                      <div className="flex flex-wrap gap-1 mt-2">
                        {interaction.tags.slice(0, 3).map((tag, index) => (
                          <span key={index} className="text-xs bg-gray-200 text-gray-700 px-2 py-1 rounded">
                            {tag}
                          </span>
                        ))}
                        {interaction.tags.length > 3 && (
                          <span className="text-xs text-gray-500">+{interaction.tags.length - 3} more</span>
                        )}
                      </div>
                    )}
                  </div>
                ))}

                {/* Loading indicator for infinite scroll */}
                {hasMoreHistory && (
                  <div ref={loadingRef} className="flex justify-center py-4">
                    {isLoadingHistory ? (
                      <Loader2 className="h-5 w-5 animate-spin text-gray-400" />
                    ) : (
                      <div className="text-sm text-gray-500">Scroll to load more...</div>
                    )}
                  </div>
                )}

                {!hasMoreHistory && interactionHistory.length > 0 && (
                  <div className="text-center py-4">
                    <span className="text-sm text-gray-500">No more interactions to load</span>
                  </div>
                )}
              </div>
            </div>

            {/* Quick Actions */}
            <div>
              <h5 className="font-medium text-gray-900 mb-3">Quick Actions</h5>
              <div className="space-y-2">
                <button className="w-full px-3 py-2 text-sm bg-blue-100 text-blue-700 rounded hover:bg-blue-200 transition-colors">
                  View Full History
                </button>
                <button className="w-full px-3 py-2 text-sm bg-green-100 text-green-700 rounded hover:bg-green-200 transition-colors">
                  Create Case
                </button>
                <button className="w-full px-3 py-2 text-sm bg-purple-100 text-purple-700 rounded hover:bg-purple-200 transition-colors">
                  Schedule Callback
                </button>
              </div>
            </div>
          </div>
        ) : customer && isLoadingContext ? (
          <div className="p-4 flex items-center justify-center">
            <Loader2 className="h-8 w-8 animate-spin text-gray-400" />
            <span className="ml-2 text-sm text-gray-600">Loading customer context...</span>
          </div>
        ) : (
          <div className="p-4 text-center text-gray-500">
            <User className="h-12 w-12 text-gray-300 mx-auto mb-3" />
            <p className="text-sm">Select an interaction to view customer context</p>
          </div>
        )}
      </div>
    </div>
  );
}