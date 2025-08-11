import { useState, useEffect, useCallback, useRef } from 'react';

interface CustomerContextData {
  customer_id: string;
  customer_profile: {
    name: string;
    email: string;
    phone: string;
    preferred_language: string;
    timezone: string;
  };
  context_info: {
    context_summary: string;
    last_interaction?: string;
    context_version: number;
  };
  emotional_profile: {
    current_state: string;
    patience_level: string;
    communication_style: string;
  };
  interaction_stats: {
    total_interactions_30d: number;
    resolution_rate: number;
    average_satisfaction?: number;
    channel_distribution: Record<string, number>;
  };
  risk_indicators: {
    churn_risk: number;
    lifetime_value: number;
    compliance_flags: string[];
  };
}

interface InteractionHistoryItem {
  interaction_id: string;
  channel: string;
  status: string;
  start_time: string;
  end_time?: string;
  duration_minutes?: number;
  agent_id?: string;
  priority: string;
  sentiment: {
    overall_sentiment: string;
    emotional_state: string;
    confidence: number;
    escalation_risk: number;
  };
  resolution: {
    is_resolved: boolean;
    resolution_type?: string;
    customer_satisfaction?: number;
    follow_up_required: boolean;
  };
  quality_scores: {
    overall_score?: number;
    compliance_score?: number;
    communication_quality?: number;
    resolution_effectiveness?: number;
  };
  tags: string[];
  ai_assistance_count: number;
}

interface UseCustomerContextReturn {
  contextData: CustomerContextData | null;
  interactionHistory: InteractionHistoryItem[];
  isLoadingContext: boolean;
  isLoadingHistory: boolean;
  hasMoreHistory: boolean;
  error: string | null;
  loadMoreHistory: () => void;
  refreshContext: () => void;
}

export function useCustomerContext(customerId: string | null): UseCustomerContextReturn {
  const [contextData, setContextData] = useState<CustomerContextData | null>(null);
  const [interactionHistory, setInteractionHistory] = useState<InteractionHistoryItem[]>([]);
  const [isLoadingContext, setIsLoadingContext] = useState(false);
  const [isLoadingHistory, setIsLoadingHistory] = useState(false);
  const [hasMoreHistory, setHasMoreHistory] = useState(true);
  const [historyPage, setHistoryPage] = useState(0);
  const [error, setError] = useState<string | null>(null);
  
  // Ref to track if component is mounted
  const isMountedRef = useRef(true);

  // Fetch customer context data
  const fetchCustomerContext = useCallback(async (id: string) => {
    if (!isMountedRef.current) return;
    
    setIsLoadingContext(true);
    setError(null);
    
    try {
      const response = await fetch(`/api/context?customer_id=${id}`);
      if (!response.ok) {
        throw new Error('Failed to fetch customer context');
      }
      
      const summaryResponse = await fetch(`/api/context/summary?customer_id=${id}`);
      if (summaryResponse.ok) {
        const summaryData = await summaryResponse.json();
        if (isMountedRef.current) {
          setContextData(summaryData);
        }
      }
    } catch (err) {
      if (isMountedRef.current) {
        setError(err instanceof Error ? err.message : 'Failed to load customer context');
      }
    } finally {
      if (isMountedRef.current) {
        setIsLoadingContext(false);
      }
    }
  }, []);

  // Fetch interaction history with pagination
  const fetchInteractionHistory = useCallback(async (id: string, page: number = 0, append: boolean = false) => {
    if (!isMountedRef.current) return;
    
    setIsLoadingHistory(true);
    setError(null);
    
    try {
      const limit = 10;
      const offset = page * limit;
      const response = await fetch(`/api/interactions/history?customer_id=${id}&limit=${limit}&offset=${offset}`);
      
      if (!response.ok) {
        throw new Error('Failed to fetch interaction history');
      }
      
      const data = await response.json();
      
      if (isMountedRef.current) {
        if (append) {
          setInteractionHistory(prev => [...prev, ...data.interactions]);
        } else {
          setInteractionHistory(data.interactions);
        }
        
        setHasMoreHistory(data.interactions.length === limit);
      }
    } catch (err) {
      if (isMountedRef.current) {
        setError(err instanceof Error ? err.message : 'Failed to load interaction history');
      }
    } finally {
      if (isMountedRef.current) {
        setIsLoadingHistory(false);
      }
    }
  }, []);

  // Load more history items
  const loadMoreHistory = useCallback(() => {
    if (!customerId || isLoadingHistory || !hasMoreHistory) return;
    
    const nextPage = historyPage + 1;
    setHistoryPage(nextPage);
    fetchInteractionHistory(customerId, nextPage, true);
  }, [customerId, isLoadingHistory, hasMoreHistory, historyPage, fetchInteractionHistory]);

  // Refresh context data
  const refreshContext = useCallback(() => {
    if (!customerId) return;
    
    setHistoryPage(0);
    setInteractionHistory([]);
    setHasMoreHistory(true);
    fetchCustomerContext(customerId);
    fetchInteractionHistory(customerId, 0, false);
  }, [customerId, fetchCustomerContext, fetchInteractionHistory]);

  // Load customer data when customerId changes
  useEffect(() => {
    if (customerId) {
      setHistoryPage(0);
      setInteractionHistory([]);
      setHasMoreHistory(true);
      fetchCustomerContext(customerId);
      fetchInteractionHistory(customerId, 0, false);
    } else {
      setContextData(null);
      setInteractionHistory([]);
      setError(null);
    }
  }, [customerId, fetchCustomerContext, fetchInteractionHistory]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      isMountedRef.current = false;
    };
  }, []);

  return {
    contextData,
    interactionHistory,
    isLoadingContext,
    isLoadingHistory,
    hasMoreHistory,
    error,
    loadMoreHistory,
    refreshContext,
  };
}