'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { ConversationalAI } from './ConversationalAI';
import { CustomerInfo } from './CustomerInfo';
import { MessageSquare, Phone, Video, FileText, HelpCircle } from 'lucide-react';

interface CustomerPortalProps {
  customerId?: string;
}

export function CustomerPortal({ customerId }: CustomerPortalProps) {
  const [activeMode, setActiveMode] = useState<'self-service' | 'chat' | 'handoff'>('self-service');
  const [customerData, setCustomerData] = useState<any>(null);

  useEffect(() => {
    // Initialize customer session
    const initializeSession = async () => {
      try {
        const response = await fetch('/api/customer/session', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ customerId })
        });
        const data = await response.json();
        setCustomerData(data);
      } catch (error) {
        console.error('Failed to initialize customer session:', error);
      }
    };

    initializeSession();
  }, [customerId]);

  const handleStartChat = () => {
    setActiveMode('chat');
  };

  const handleRequestAgent = () => {
    setActiveMode('handoff');
  };

  return (
    <div className="container mx-auto px-4 py-8 max-w-6xl">
      {/* Header */}
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold text-gray-900 mb-2">
          Customer Support Portal
        </h1>
        <p className="text-lg text-gray-600">
          Get instant help with our AI assistant or connect with a human agent
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Chat Interface */}
        <div className="lg:col-span-2">
          {activeMode === 'self-service' && (
            <Card className="h-[600px]">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <HelpCircle className="h-5 w-5" />
                  How can we help you today?
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <Button
                    onClick={handleStartChat}
                    className="h-20 flex flex-col items-center gap-2"
                    variant="outline"
                  >
                    <MessageSquare className="h-6 w-6" />
                    Start Chat
                  </Button>
                  <Button
                    onClick={() => setActiveMode('chat')}
                    className="h-20 flex flex-col items-center gap-2"
                    variant="outline"
                  >
                    <Phone className="h-6 w-6" />
                    Voice Support
                  </Button>
                  <Button
                    onClick={() => setActiveMode('chat')}
                    className="h-20 flex flex-col items-center gap-2"
                    variant="outline"
                  >
                    <Video className="h-6 w-6" />
                    Video Call
                  </Button>
                  <Button
                    onClick={() => setActiveMode('chat')}
                    className="h-20 flex flex-col items-center gap-2"
                    variant="outline"
                  >
                    <FileText className="h-6 w-6" />
                    Documentation
                  </Button>
                </div>
                
                {/* Quick Help Options */}
                <div className="mt-8">
                  <h3 className="text-lg font-semibold mb-4">Quick Help</h3>
                  <div className="space-y-2">
                    <Button
                      variant="ghost"
                      className="w-full justify-start"
                      onClick={handleStartChat}
                    >
                      Account Issues
                    </Button>
                    <Button
                      variant="ghost"
                      className="w-full justify-start"
                      onClick={handleStartChat}
                    >
                      Billing Questions
                    </Button>
                    <Button
                      variant="ghost"
                      className="w-full justify-start"
                      onClick={handleStartChat}
                    >
                      Technical Support
                    </Button>
                    <Button
                      variant="ghost"
                      className="w-full justify-start"
                      onClick={handleStartChat}
                    >
                      Product Information
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}

          {(activeMode === 'chat' || activeMode === 'handoff') && (
            <ConversationalAI
              customerId={customerData?.customerId}
              mode={activeMode}
              onRequestAgent={handleRequestAgent}
              onBackToSelfService={() => setActiveMode('self-service')}
            />
          )}
        </div>

        {/* Customer Info Sidebar */}
        <div className="lg:col-span-1">
          <CustomerInfo customerData={customerData} />
        </div>
      </div>
    </div>
  );
}