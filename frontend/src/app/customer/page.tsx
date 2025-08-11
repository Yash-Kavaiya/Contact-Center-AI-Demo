'use client';

import { CustomerPortal } from '@/components/customer/CustomerPortal';
import Navigation from '@/components/ui/navigation';

export default function CustomerPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <Navigation />
      <CustomerPortal />
    </div>
  );
}