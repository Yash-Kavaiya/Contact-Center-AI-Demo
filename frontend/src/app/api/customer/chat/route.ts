import { NextRequest, NextResponse } from 'next/server';

interface ChatRequest {
  customerId: string;
  message: string;
  type: 'text' | 'voice';
  context: {
    conversationHistory: any[];
    mode: 'chat' | 'handoff';
  };
}

export async function POST(request: NextRequest) {
  try {
    const { customerId, message, type, context }: ChatRequest = await request.json();

    // Analyze message for intent and determine if handoff is needed
    const requiresHandoff = analyzeForHandoff(message, context);
    
    // Prepare context for AI processing
    const aiContext = {
      customerId,
      conversationHistory: context.conversationHistory,
      customerProfile: await getCustomerProfile(customerId),
      currentIntent: extractIntent(message),
      entities: extractEntities(message),
      sentiment: analyzeSentiment(message)
    };

    // Send to backend AI Context Service
    try {
      const backendResponse = await fetch('http://localhost:8000/api/context/process-message', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          customerId,
          message,
          messageType: type,
          context: aiContext,
          requiresHandoff
        })
      });

      if (backendResponse.ok) {
        const backendData = await backendResponse.json();
        return NextResponse.json({
          success: true,
          requiresHandoff: backendData.requiresHandoff || requiresHandoff,
          context: backendData.context,
          processingId: backendData.processingId
        });
      }
    } catch (error) {
      console.warn('Backend not available, using mock processing:', error);
    }

    // Mock AI processing for development
    const mockResponse = await mockAIProcessing(message, aiContext);

    return NextResponse.json({
      success: true,
      requiresHandoff,
      context: aiContext,
      mockResponse,
      processingId: `mock_${Date.now()}`
    });

  } catch (error) {
    console.error('Failed to process chat message:', error);
    return NextResponse.json(
      { error: 'Failed to process message' },
      { status: 500 }
    );
  }
}

function analyzeForHandoff(message: string, context: any): boolean {
  const handoffTriggers = [
    'speak to agent',
    'human agent',
    'representative',
    'manager',
    'escalate',
    'complaint',
    'cancel',
    'refund',
    'billing issue',
    'technical problem'
  ];

  const messageText = message.toLowerCase();
  return handoffTriggers.some(trigger => messageText.includes(trigger)) ||
         context.mode === 'handoff';
}

function extractIntent(message: string): string {
  const intents = {
    'account': ['account', 'profile', 'settings', 'password'],
    'billing': ['bill', 'payment', 'charge', 'invoice', 'refund'],
    'technical': ['error', 'bug', 'not working', 'broken', 'issue'],
    'information': ['how', 'what', 'when', 'where', 'why', 'help'],
    'complaint': ['complaint', 'problem', 'dissatisfied', 'unhappy']
  };

  const messageText = message.toLowerCase();
  
  for (const [intent, keywords] of Object.entries(intents)) {
    if (keywords.some(keyword => messageText.includes(keyword))) {
      return intent;
    }
  }
  
  return 'general';
}

function extractEntities(message: string): any[] {
  // Simple entity extraction - in production would use NLP service
  const entities = [];
  
  // Extract email addresses
  const emailRegex = /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b/g;
  const emails = message.match(emailRegex);
  if (emails) {
    entities.push(...emails.map(email => ({ type: 'email', value: email })));
  }
  
  // Extract phone numbers
  const phoneRegex = /\b\d{3}-\d{3}-\d{4}\b|\b\(\d{3}\)\s*\d{3}-\d{4}\b/g;
  const phones = message.match(phoneRegex);
  if (phones) {
    entities.push(...phones.map(phone => ({ type: 'phone', value: phone })));
  }
  
  return entities;
}

function analyzeSentiment(message: string): { score: number; label: string } {
  // Simple sentiment analysis - in production would use ML service
  const positiveWords = ['good', 'great', 'excellent', 'happy', 'satisfied', 'love', 'perfect'];
  const negativeWords = ['bad', 'terrible', 'awful', 'hate', 'angry', 'frustrated', 'problem'];
  
  const messageText = message.toLowerCase();
  let score = 0;
  
  positiveWords.forEach(word => {
    if (messageText.includes(word)) score += 1;
  });
  
  negativeWords.forEach(word => {
    if (messageText.includes(word)) score -= 1;
  });
  
  // Normalize to -1 to 1 scale
  const normalizedScore = Math.max(-1, Math.min(1, score / 3));
  
  let label = 'neutral';
  if (normalizedScore > 0.3) label = 'positive';
  else if (normalizedScore < -0.3) label = 'negative';
  
  return { score: normalizedScore, label };
}

async function getCustomerProfile(customerId: string) {
  // Mock customer profile - would fetch from CRM/database
  return {
    id: customerId,
    tier: 'Premium',
    preferences: {
      language: 'en',
      communicationStyle: 'friendly'
    },
    history: {
      totalInteractions: 12,
      averageSatisfaction: 4.2,
      commonIssues: ['billing', 'technical']
    }
  };
}

async function mockAIProcessing(message: string, context: any) {
  // Mock AI response generation
  const responses = {
    'account': "I can help you with your account. What specific account information do you need?",
    'billing': "I understand you have a billing question. Let me look up your account details.",
    'technical': "I'm here to help with technical issues. Can you describe what's not working?",
    'information': "I'd be happy to provide information. What would you like to know?",
    'complaint': "I'm sorry to hear you're having an issue. Let me connect you with someone who can help.",
    'general': "I'm here to help! Could you please provide more details about what you need assistance with?"
  };

  const intent = context.currentIntent || 'general';
  const response = responses[intent as keyof typeof responses] || responses.general;

  return {
    response,
    confidence: 0.85,
    intent,
    suggestedActions: [
      'View account details',
      'Check recent transactions',
      'Contact support'
    ]
  };
}