'use client';

import SupervisorDashboard from '@/components/supervisor/SupervisorDashboard';
import Navigation from '@/components/ui/navigation';

export default function SupervisorPage() {
  return (
    <div className="h-screen bg-gray-50 flex flex-col">
      <Navigation />
      <div className="flex-1 overflow-hidden">
        <SupervisorDashboard />
      </div>
    </div>
  );
}