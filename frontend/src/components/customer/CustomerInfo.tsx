'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { User, Clock, MessageSquare, Star, AlertCircle } from 'lucide-react';

interface CustomerInfoProps {
  customerData?: {
    customerId: string;
    name?: string;
    email?: string;
    phone?: string;
    tier?: string;
    lastContact?: string;
    totalInteractions?: number;
    satisfactionScore?: number;
    openIssues?: number;
    preferredChannel?: string;
  };
}

export function CustomerInfo({ customerData }: CustomerInfoProps) {
  if (!customerData) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <User className="h-5 w-5" />
            Customer Information
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center text-gray-500 py-8">
            <User className="h-12 w-12 mx-auto mb-4 opacity-50" />
            <p>Loading customer information...</p>
          </div>
        </CardContent>
      </Card>
    );
  }

  const getTierColor = (tier?: string) => {
    switch (tier?.toLowerCase()) {
      case 'premium':
        return 'bg-yellow-100 text-yellow-800';
      case 'gold':
        return 'bg-amber-100 text-amber-800';
      case 'silver':
        return 'bg-gray-100 text-gray-800';
      default:
        return 'bg-blue-100 text-blue-800';
    }
  };

  const getSatisfactionColor = (score?: number) => {
    if (!score) return 'text-gray-400';
    if (score >= 4) return 'text-green-600';
    if (score >= 3) return 'text-yellow-600';
    return 'text-red-600';
  };

  return (
    <div className="space-y-6">
      {/* Customer Profile */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <User className="h-5 w-5" />
            Customer Profile
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <h3 className="font-semibold text-lg">
              {customerData.name || 'Anonymous Customer'}
            </h3>
            <p className="text-sm text-gray-600">ID: {customerData.customerId}</p>
          </div>
          
          {customerData.tier && (
            <Badge className={getTierColor(customerData.tier)}>
              {customerData.tier.toUpperCase()} TIER
            </Badge>
          )}

          <div className="space-y-2">
            {customerData.email && (
              <div className="text-sm">
                <span className="font-medium">Email:</span> {customerData.email}
              </div>
            )}
            {customerData.phone && (
              <div className="text-sm">
                <span className="font-medium">Phone:</span> {customerData.phone}
              </div>
            )}
            {customerData.preferredChannel && (
              <div className="text-sm">
                <span className="font-medium">Preferred Channel:</span> {customerData.preferredChannel}
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Interaction History */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <MessageSquare className="h-5 w-5" />
            Interaction Summary
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">
                {customerData.totalInteractions || 0}
              </div>
              <div className="text-sm text-gray-600">Total Contacts</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">
                {customerData.openIssues || 0}
              </div>
              <div className="text-sm text-gray-600">Open Issues</div>
            </div>
          </div>

          {customerData.lastContact && (
            <div className="flex items-center gap-2 text-sm">
              <Clock className="h-4 w-4 text-gray-400" />
              <span>Last contact: {new Date(customerData.lastContact).toLocaleDateString()}</span>
            </div>
          )}

          {customerData.satisfactionScore && (
            <div className="flex items-center gap-2">
              <Star className={`h-4 w-4 ${getSatisfactionColor(customerData.satisfactionScore)}`} />
              <span className="text-sm">
                Satisfaction: {customerData.satisfactionScore.toFixed(1)}/5.0
              </span>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Quick Actions</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2">
          <button className="w-full text-left p-2 rounded hover:bg-gray-50 text-sm">
            View Full History
          </button>
          <button className="w-full text-left p-2 rounded hover:bg-gray-50 text-sm">
            Update Preferences
          </button>
          <button className="w-full text-left p-2 rounded hover:bg-gray-50 text-sm">
            Download Transcript
          </button>
          <button className="w-full text-left p-2 rounded hover:bg-gray-50 text-sm flex items-center gap-2">
            <AlertCircle className="h-4 w-4" />
            Report Issue
          </button>
        </CardContent>
      </Card>

      {/* System Status */}
      <Card>
        <CardHeader>
          <CardTitle>System Status</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span>AI Assistant</span>
              <Badge className="bg-green-100 text-green-800">Online</Badge>
            </div>
            <div className="flex items-center justify-between text-sm">
              <span>Human Agents</span>
              <Badge className="bg-green-100 text-green-800">Available</Badge>
            </div>
            <div className="flex items-center justify-between text-sm">
              <span>Avg. Wait Time</span>
              <span className="text-gray-600">2-3 minutes</span>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}