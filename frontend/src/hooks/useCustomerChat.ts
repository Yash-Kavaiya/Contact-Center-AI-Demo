'use client';

import { useState, useCallback, useRef } from 'react';
import { useWebSocket } from './useWebSocket';

interface Message {
  id: string;
  type: 'user' | 'ai' | 'system';
  content: string;
  timestamp: Date;
  metadata?: {
    confidence?: number;
    intent?: string;
    entities?: any[];
  };
}

interface UseCustomerChatOptions {
  customerId: string;
  onHandoffRequested?: () => void;
  onError?: (error: string) => void;
}

interface UseCustomerChatReturn {
  messages: Message[];
  isConnected: boolean;
  isTyping: boolean;
  sendMessage: (content: string, type?: 'text' | 'voice') => Promise<void>;
  sendVoiceMessage: (audioBlob: Blob) => Promise<void>;
  clearMessages: () => void;
  requestHandoff: () => void;
}

export function useCustomerChat({
  customerId,
  onHandoffRequested,
  onError
}: UseCustomerChatOptions): UseCustomerChatReturn {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isTyping, setIsTyping] = useState(false);
  const processingRef = useRef<Set<string>>(new Set());

  const { isConnected, sendMessage: sendWebSocketMessage } = useWebSocket({
    url: `ws://localhost:8000/ws/customer/${customerId}`,
    clientType: 'agent', // Using agent type for now, should be 'customer'
    onMessage: handleWebSocketMessage,
    onError: (error) => {
      console.error('WebSocket error:', error);
      onError?.('Connection error occurred');
    }
  });

  function handleWebSocketMessage(message: any) {
    try {
      if (message.type === 'ai_response') {
        const aiMessage: Message = {
          id: message.data.id || Date.now().toString(),
          type: 'ai',
          content: message.data.response,
          timestamp: new Date(message.data.timestamp || Date.now()),
          metadata: message.data.metadata
        };
        
        setMessages(prev => [...prev, aiMessage]);
        setIsTyping(false);
        
        // Remove from processing set
        if (message.data.processingId) {
          processingRef.current.delete(message.data.processingId);
        }
      } else if (message.type === 'agent_handoff') {
        const systemMessage: Message = {
          id: Date.now().toString(),
          type: 'system',
          content: message.data.message || 'Connecting you with a human agent...',
          timestamp: new Date()
        };
        
        setMessages(prev => [...prev, systemMessage]);
        setIsTyping(false);
        onHandoffRequested?.();
      } else if (message.type === 'typing_indicator') {
        setIsTyping(message.data.isTyping);
      } else if (message.type === 'error') {
        onError?.(message.data.message || 'An error occurred');
        setIsTyping(false);
      }
    } catch (error) {
      console.error('Error processing WebSocket message:', error);
      onError?.('Failed to process message');
    }
  }

  const sendMessage = useCallback(async (content: string, type: 'text' | 'voice' = 'text') => {
    if (!content.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setIsTyping(true);

    try {
      // Send to API for processing
      const response = await fetch('/api/customer/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          customerId,
          message: content,
          type,
          context: {
            conversationHistory: messages.slice(-5), // Last 5 messages for context
            mode: 'chat'
          }
        })
      });

      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.error || 'Failed to send message');
      }

      if (data.requiresHandoff) {
        onHandoffRequested?.();
        return;
      }

      // Track processing ID to avoid duplicates
      if (data.processingId) {
        processingRef.current.add(data.processingId);
      }

      // Send via WebSocket for real-time processing
      if (isConnected) {
        sendWebSocketMessage({
          type: 'customer_message',
          data: {
            customerId,
            message: content,
            messageType: type,
            context: data.context,
            processingId: data.processingId
          }
        });
      } else {
        // Fallback to mock response if WebSocket not connected
        setTimeout(() => {
          const mockResponse: Message = {
            id: Date.now().toString(),
            type: 'ai',
            content: data.mockResponse?.response || "I'm here to help! Could you please provide more details?",
            timestamp: new Date(),
            metadata: data.mockResponse
          };
          setMessages(prev => [...prev, mockResponse]);
          setIsTyping(false);
        }, 1000 + Math.random() * 2000);
      }

    } catch (error) {
      console.error('Failed to send message:', error);
      setIsTyping(false);
      
      const errorMessage: Message = {
        id: Date.now().toString(),
        type: 'system',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
      
      onError?.(error instanceof Error ? error.message : 'Failed to send message');
    }
  }, [customerId, messages, isConnected, sendWebSocketMessage, onHandoffRequested, onError]);

  const sendVoiceMessage = useCallback(async (audioBlob: Blob) => {
    try {
      setIsTyping(true);
      
      const formData = new FormData();
      formData.append('audio', audioBlob);
      formData.append('customerId', customerId);

      const response = await fetch('/api/customer/speech-to-text', {
        method: 'POST',
        body: formData
      });

      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.error || 'Failed to transcribe audio');
      }

      if (data.transcript) {
        await sendMessage(data.transcript, 'voice');
      } else {
        throw new Error('No transcript received');
      }

    } catch (error) {
      console.error('Failed to process voice message:', error);
      setIsTyping(false);
      onError?.(error instanceof Error ? error.message : 'Failed to process voice message');
    }
  }, [customerId, sendMessage, onError]);

  const clearMessages = useCallback(() => {
    setMessages([]);
    setIsTyping(false);
    processingRef.current.clear();
  }, []);

  const requestHandoff = useCallback(() => {
    const handoffMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: 'I would like to speak with a human agent',
      timestamp: new Date()
    };

    setMessages(prev => [...prev, handoffMessage]);
    sendMessage('I would like to speak with a human agent');
  }, [sendMessage]);

  return {
    messages,
    isConnected,
    isTyping,
    sendMessage,
    sendVoiceMessage,
    clearMessages,
    requestHandoff
  };
}