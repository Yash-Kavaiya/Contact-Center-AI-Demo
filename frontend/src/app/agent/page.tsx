'use client';

import React from 'react';
import { InteractionProvider } from '@/contexts/InteractionContext';
import AgentDesktop from '@/components/agent/AgentDesktop';
import Navigation from '@/components/ui/navigation';

export default function AgentPage() {
  return (
    <InteractionProvider>
      <div className="h-screen bg-gray-50 flex flex-col">
        <Navigation />
        <div className="flex-1 overflow-hidden">
          <AgentDesktop />
        </div>
      </div>
    </InteractionProvider>
  );
}