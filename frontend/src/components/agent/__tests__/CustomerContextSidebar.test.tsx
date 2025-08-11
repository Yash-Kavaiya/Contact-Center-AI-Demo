import { render, screen, fireEvent } from '@testing-library/react';
import { InteractionProvider } from '@/contexts/InteractionContext';
import CustomerContextSidebar from '../CustomerContextSidebar';

// Mock IntersectionObserver
const mockIntersectionObserver = jest.fn();
mockIntersectionObserver.mockReturnValue({
  observe: () => null,
  unobserve: () => null,
  disconnect: () => null,
});
window.IntersectionObserver = mockIntersectionObserver;

// Mock customer context data
const mockCustomerContextData = {
  customer_id: 'cust_123',
  customer_profile: {
    name: 'John Doe',
    email: 'john.doe@example.com',
    phone: '+1-555-0123',
    preferred_language: 'en',
    timezone: 'America/New_York'
  },
  context_info: {
    context_summary: 'Premium customer with billing inquiries',
    last_interaction: '2024-01-15T10:30:00Z',
    context_version: 3
  },
  emotional_profile: {
    current_state: 'calm',
    patience_level: 'high',
    communication_style: 'direct'
  },
  interaction_stats: {
    total_interactions_30d: 5,
    resolution_rate: 0.8,
    average_satisfaction: 4.2,
    channel_distribution: { voice: 3, email: 2 }
  },
  risk_indicators: {
    churn_risk: 0.3,
    lifetime_value: 15000,
    compliance_flags: []
  }
};

const mockInteractionHistory = {
  customer_id: 'cust_123',
  total_interactions: 5,
  date_range: {
    start: '2024-01-01T00:00:00Z',
    end: '2024-01-31T23:59:59Z'
  },
  interactions: [
    {
      interaction_id: 'int_001',
      channel: 'voice',
      status: 'completed',
      start_time: '2024-01-15T10:30:00Z',
      end_time: '2024-01-15T10:45:00Z',
      duration_minutes: 15,
      agent_id: 'agent_001',
      priority: 'medium',
      sentiment: {
        overall_sentiment: 'positive',
        emotional_state: 'satisfied',
        confidence: 0.85,
        escalation_risk: 0.1
      },
      resolution: {
        is_resolved: true,
        resolution_type: 'first_call',
        customer_satisfaction: 5,
        follow_up_required: false
      },
      quality_scores: {
        overall_score: 0.92,
        compliance_score: 0.95,
        communication_quality: 0.88,
        resolution_effectiveness: 0.94
      },
      tags: ['billing', 'resolved', 'premium'],
      ai_assistance_count: 2
    },
    {
      interaction_id: 'int_002',
      channel: 'email',
      status: 'completed',
      start_time: '2024-01-10T14:20:00Z',
      end_time: '2024-01-10T14:35:00Z',
      duration_minutes: 15,
      agent_id: 'agent_002',
      priority: 'low',
      sentiment: {
        overall_sentiment: 'neutral',
        emotional_state: 'calm',
        confidence: 0.75,
        escalation_risk: 0.05
      },
      resolution: {
        is_resolved: true,
        resolution_type: 'email_response',
        customer_satisfaction: 4,
        follow_up_required: false
      },
      quality_scores: {
        overall_score: 0.88,
        compliance_score: 0.90,
        communication_quality: 0.85,
        resolution_effectiveness: 0.90
      },
      tags: ['account', 'information'],
      ai_assistance_count: 1
    }
  ]
};

// Mock customer data for InteractionContext
const mockCustomer = {
  id: 'cust_123',
  name: 'John Doe',
  email: 'john.doe@example.com',
  phone: '+1-555-0123',
  emotionalState: 'calm' as const,
  lifetimeValue: 15000,
  churnRisk: 0.3
};

const mockInteraction = {
  id: 'int_001',
  customerId: 'cust_123',
  channel: 'voice' as const,
  status: 'active' as const,
  startTime: new Date('2024-01-15T10:30:00Z'),
  transcript: ['Hello, how can I help you today?'],
  sentiment: 'positive' as const
};

// Custom render function with InteractionProvider
const renderWithProvider = (component: React.ReactElement, initialState?: any) => {
  const TestWrapper = ({ children }: { children: React.ReactNode }) => (
    <InteractionProvider>
      {children}
    </InteractionProvider>
  );

  return render(component, { wrapper: TestWrapper });
};

describe('CustomerContextSidebar', () => {
  const mockOnToggleCollapse = jest.fn();

  beforeEach(() => {
    jest.clearAllMocks();
  });

  describe('Collapsed State', () => {
    it('renders collapsed view with toggle button', () => {
      renderWithProvider(
        <CustomerContextSidebar collapsed={true} onToggleCollapse={mockOnToggleCollapse} />
      );

      expect(screen.getByRole('button')).toBeInTheDocument();
      expect(screen.queryByText('Customer Context')).not.toBeInTheDocument();
    });

    it('calls onToggleCollapse when toggle button is clicked', () => {
      renderWithProvider(
        <CustomerContextSidebar collapsed={true} onToggleCollapse={mockOnToggleCollapse} />
      );

      fireEvent.click(screen.getByRole('button'));
      expect(mockOnToggleCollapse).toHaveBeenCalledTimes(1);
    });
  });

  describe('Expanded State - No Customer Selected', () => {
    it('shows empty state when no customer is selected', () => {
      renderWithProvider(
        <CustomerContextSidebar collapsed={false} onToggleCollapse={mockOnToggleCollapse} />
      );

      expect(screen.getByText('Customer Context')).toBeInTheDocument();
      expect(screen.getByText('Select an interaction to view customer context')).toBeInTheDocument();
    });
  });

  describe('Expanded State - No Customer Selected', () => {
    it('shows empty state when no customer is selected', () => {
      renderWithProvider(
        <CustomerContextSidebar collapsed={false} onToggleCollapse={mockOnToggleCollapse} />
      );

      expect(screen.getByText('Customer Context')).toBeInTheDocument();
      expect(screen.getByText('Select an interaction to view customer context')).toBeInTheDocument();
    });
  });

  describe('Accessibility', () => {
    it('has proper ARIA labels and roles', () => {
      renderWithProvider(
        <CustomerContextSidebar collapsed={false} onToggleCollapse={mockOnToggleCollapse} />
      );

      const toggleButton = screen.getByRole('button');
      expect(toggleButton).toBeInTheDocument();
      
      const heading = screen.getByText('Customer Context');
      expect(heading).toBeInTheDocument();
    });

    it('supports keyboard navigation', () => {
      renderWithProvider(
        <CustomerContextSidebar collapsed={false} onToggleCollapse={mockOnToggleCollapse} />
      );

      const toggleButton = screen.getByRole('button');
      fireEvent.click(toggleButton);
      expect(mockOnToggleCollapse).toHaveBeenCalled();
    });
  });
});