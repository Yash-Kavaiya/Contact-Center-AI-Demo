'use client';

import React, { useEffect } from 'react';
import { InteractionProvider, useInteraction } from '@/contexts/InteractionContext';
import AgentDesktop from '@/components/agent/AgentDesktop';
import Navigation from '@/components/ui/navigation';

function DemoContent() {
  const { dispatch } = useInteraction();

  useEffect(() => {
    // Add demo customer
    dispatch({
      type: 'ADD_CUSTOMER',
      payload: {
        id: 'cust-001',
        name: 'John Smith',
        email: 'john.smith@example.com',
        phone: '+1 (555) 123-4567',
        emotionalState: 'frustrated',
        lifetimeValue: 15000,
        churnRisk: 0.75
      }
    });

    // Add demo interactions
    setTimeout(() => {
      dispatch({
        type: 'ADD_INTERACTION',
        payload: {
          id: 'int-001',
          customerId: 'cust-001',
          channel: 'voice',
          status: 'active',
          startTime: new Date(),
          transcript: ['Customer: Hi, I need help with my order'],
          sentiment: 'negative'
        }
      });
    }, 1000);

    setTimeout(() => {
      dispatch({
        type: 'ADD_INTERACTION',
        payload: {
          id: 'int-002',
          customerId: 'cust-001',
          channel: 'chat',
          status: 'hold',
          startTime: new Date(Date.now() - 300000),
          transcript: ['Customer: I have a question about billing'],
          sentiment: 'neutral'
        }
      });
    }, 2000);

    // Select the first interaction
    setTimeout(() => {
      dispatch({ type: 'SELECT_INTERACTION', payload: 'int-001' });
    }, 3000);
  }, [dispatch]);

  return <AgentDesktop />;
}

export default function DemoPage() {
  return (
    <InteractionProvider>
      <div className="h-screen bg-gray-50 flex flex-col">
        <Navigation />
        <div className="flex-1 overflow-hidden">
          <DemoContent />
        </div>
      </div>
    </InteractionProvider>
  );
}