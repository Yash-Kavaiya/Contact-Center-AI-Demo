import { render, screen } from '@testing-library/react';
import { InteractionProvider } from '@/contexts/InteractionContext';
import AgentDesktop from '../AgentDesktop';
import { it } from 'node:test';
import { it } from 'node:test';
import { it } from 'node:test';
import { describe } from 'node:test';

// Mock the components to avoid complex dependencies in unit tests
jest.mock('../InteractionTabs', () => {
  return function MockInteractionTabs() {
    return <div data-testid="interaction-tabs">Interaction Tabs</div>;
  };
});

jest.mock('../AIAssistantPanel', () => {
  return function MockAIAssistantPanel() {
    return <div data-testid="ai-assistant-panel">AI Assistant Panel</div>;
  };
});

jest.mock('../CustomerContextSidebar', () => {
  return function MockCustomerContextSidebar() {
    return <div data-testid="customer-context-sidebar">Customer Context Sidebar</div>;
  };
});

jest.mock('../AgentStatusBar', () => {
  return function MockAgentStatusBar() {
    return <div data-testid="agent-status-bar">Agent Status Bar</div>;
  };
});

describe('AgentDesktop', () => {
  const renderWithProvider = (component: React.ReactElement) => {
    return render(
      <InteractionProvider>
        {component}
      </InteractionProvider>
    );
  };

  it('renders all main components', () => {
    renderWithProvider(<AgentDesktop />);
    
    expect(screen.getByTestId('agent-status-bar')).toBeInTheDocument();
    expect(screen.getByTestId('interaction-tabs')).toBeInTheDocument();
    expect(screen.getByTestId('ai-assistant-panel')).toBeInTheDocument();
    expect(screen.getByTestId('customer-context-sidebar')).toBeInTheDocument();
  });

  it('shows empty state when no interaction is selected', () => {
    renderWithProvider(<AgentDesktop />);
    
    expect(screen.getByText('Ready for Interactions')).toBeInTheDocument();
    expect(screen.getByText(/Your unified omnichannel workspace is ready/)).toBeInTheDocument();
  });

  it('has responsive layout structure', () => {
    renderWithProvider(<AgentDesktop />);
    
    const mainContainer = screen.getByText('Ready for Interactions').closest('div');
    expect(mainContainer).toBeInTheDocument();
  });
});