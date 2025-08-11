'use client';

import React from 'react';
import { Bot, Lightbulb, AlertCircle, TrendingUp } from 'lucide-react';

export default function AIAssistantPanel() {
  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="p-4 border-b border-gray-200 bg-white">
        <div className="flex items-center space-x-2">
          <div className="p-2 bg-blue-100 rounded-full">
            <Bot className="h-4 w-4 text-blue-600" />
          </div>
          <h3 className="font-medium text-gray-900">AI Assistant</h3>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 p-4 space-y-4 overflow-y-auto">
        {/* AI Suggestions */}
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center space-x-2 mb-3">
            <Lightbulb className="h-4 w-4 text-yellow-500" />
            <h4 className="font-medium text-gray-900">Suggestions</h4>
          </div>
          <div className="space-y-2">
            <div className="p-2 bg-blue-50 rounded text-sm text-blue-800">
              Customer seems frustrated. Consider offering a discount or escalation.
            </div>
            <div className="p-2 bg-green-50 rounded text-sm text-green-800">
              Similar issue resolved with account reset. Suggest this solution.
            </div>
          </div>
        </div>

        {/* Alerts */}
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center space-x-2 mb-3">
            <AlertCircle className="h-4 w-4 text-red-500" />
            <h4 className="font-medium text-gray-900">Alerts</h4>
          </div>
          <div className="space-y-2">
            <div className="p-2 bg-red-50 rounded text-sm text-red-800">
              High-value customer - Handle with priority
            </div>
          </div>
        </div>

        {/* Performance */}
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center space-x-2 mb-3">
            <TrendingUp className="h-4 w-4 text-green-500" />
            <h4 className="font-medium text-gray-900">Performance</h4>
          </div>
          <div className="space-y-2 text-sm text-gray-600">
            <div className="flex justify-between">
              <span>Avg Handle Time</span>
              <span className="font-medium">4:32</span>
            </div>
            <div className="flex justify-between">
              <span>CSAT Score</span>
              <span className="font-medium text-green-600">4.8/5</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}