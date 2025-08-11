'use client';

import React, { createContext, useContext, useReducer, ReactNode } from 'react';

// Types for interaction management
export interface Customer {
  id: string;
  name: string;
  email: string;
  phone: string;
  emotionalState: 'calm' | 'frustrated' | 'happy' | 'confused';
  lifetimeValue: number;
  churnRisk: number;
}

export interface Interaction {
  id: string;
  customerId: string;
  channel: 'voice' | 'email' | 'chat' | 'messaging' | 'video';
  status: 'active' | 'hold' | 'completed' | 'transferred';
  startTime: Date;
  transcript: string[];
  sentiment: 'positive' | 'neutral' | 'negative';
}

export interface InteractionState {
  activeInteractions: Interaction[];
  selectedInteraction: Interaction | null;
  customers: Record<string, Customer>;
  isConnected: boolean;
}

type InteractionAction =
  | { type: 'ADD_INTERACTION'; payload: Interaction }
  | { type: 'UPDATE_INTERACTION'; payload: Interaction }
  | { type: 'REMOVE_INTERACTION'; payload: string }
  | { type: 'SELECT_INTERACTION'; payload: string | null }
  | { type: 'ADD_CUSTOMER'; payload: Customer }
  | { type: 'UPDATE_CUSTOMER'; payload: Customer }
  | { type: 'SET_CONNECTION_STATUS'; payload: boolean }
  | { type: 'ADD_TRANSCRIPT_MESSAGE'; payload: { interactionId: string; message: string } };

const initialState: InteractionState = {
  activeInteractions: [],
  selectedInteraction: null,
  customers: {},
  isConnected: false,
};

function interactionReducer(state: InteractionState, action: InteractionAction): InteractionState {
  switch (action.type) {
    case 'ADD_INTERACTION':
      return {
        ...state,
        activeInteractions: [...state.activeInteractions, action.payload],
      };
    
    case 'UPDATE_INTERACTION':
      return {
        ...state,
        activeInteractions: state.activeInteractions.map(interaction =>
          interaction.id === action.payload.id ? action.payload : interaction
        ),
        selectedInteraction: state.selectedInteraction?.id === action.payload.id 
          ? action.payload 
          : state.selectedInteraction,
      };
    
    case 'REMOVE_INTERACTION':
      return {
        ...state,
        activeInteractions: state.activeInteractions.filter(interaction => 
          interaction.id !== action.payload
        ),
        selectedInteraction: state.selectedInteraction?.id === action.payload 
          ? null 
          : state.selectedInteraction,
      };
    
    case 'SELECT_INTERACTION':
      return {
        ...state,
        selectedInteraction: action.payload 
          ? state.activeInteractions.find(i => i.id === action.payload) || null
          : null,
      };
    
    case 'ADD_CUSTOMER':
      return {
        ...state,
        customers: {
          ...state.customers,
          [action.payload.id]: action.payload,
        },
      };
    
    case 'UPDATE_CUSTOMER':
      return {
        ...state,
        customers: {
          ...state.customers,
          [action.payload.id]: action.payload,
        },
      };
    
    case 'SET_CONNECTION_STATUS':
      return {
        ...state,
        isConnected: action.payload,
      };
    
    case 'ADD_TRANSCRIPT_MESSAGE':
      return {
        ...state,
        activeInteractions: state.activeInteractions.map(interaction =>
          interaction.id === action.payload.interactionId
            ? {
                ...interaction,
                transcript: [...interaction.transcript, action.payload.message],
              }
            : interaction
        ),
        selectedInteraction: state.selectedInteraction?.id === action.payload.interactionId
          ? {
              ...state.selectedInteraction,
              transcript: [...state.selectedInteraction.transcript, action.payload.message],
            }
          : state.selectedInteraction,
      };
    
    default:
      return state;
  }
}

interface InteractionContextType {
  state: InteractionState;
  dispatch: React.Dispatch<InteractionAction>;
}

const InteractionContext = createContext<InteractionContextType | undefined>(undefined);

export function InteractionProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(interactionReducer, initialState);

  return (
    <InteractionContext.Provider value={{ state, dispatch }}>
      {children}
    </InteractionContext.Provider>
  );
}

export function useInteraction() {
  const context = useContext(InteractionContext);
  if (context === undefined) {
    throw new Error('useInteraction must be used within an InteractionProvider');
  }
  return context;
}