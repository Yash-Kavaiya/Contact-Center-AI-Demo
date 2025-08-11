'use client';

import { useState, useEffect, useRef, useCallback } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { useWebSocket } from '@/hooks/useWebSocket';
import { 
  Send, 
  Mic, 
  MicOff, 
  Camera, 
  CameraOff, 
  User, 
  Bot,
  ArrowLeft,
  Phone
} from 'lucide-react';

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

interface ConversationalAIProps {
  customerId?: string;
  mode: 'chat' | 'handoff';
  onRequestAgent: () => void;
  onBackToSelfService: () => void;
}

export function ConversationalAI({ 
  customerId, 
  mode, 
  onRequestAgent, 
  onBackToSelfService 
}: ConversationalAIProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [isVideoEnabled, setIsVideoEnabled] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  const [handoffRequested, setHandoffRequested] = useState(false);
  
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | null>(null);

  // WebSocket connection for real-time chat
  const { isConnected, sendMessage } = useWebSocket({
    url: `ws://localhost:8000/ws/customer/${customerId || 'anonymous'}`,
    clientType: 'agent', // Using agent type for now, should be 'customer'
    onMessage: handleWebSocketMessage
  });

  function handleWebSocketMessage(message: any) {
    if (message.type === 'ai_response') {
      const aiMessage: Message = {
        id: Date.now().toString(),
        type: 'ai',
        content: message.data.response,
        timestamp: new Date(),
        metadata: message.data.metadata
      };
      setMessages(prev => [...prev, aiMessage]);
      setIsTyping(false);
    } else if (message.type === 'agent_handoff') {
      setHandoffRequested(true);
      const systemMessage: Message = {
        id: Date.now().toString(),
        type: 'system',
        content: 'Connecting you with a human agent...',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, systemMessage]);
    }
  }

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Initialize conversation
    const welcomeMessage: Message = {
      id: 'welcome',
      type: 'ai',
      content: mode === 'handoff' 
        ? 'I understand you\'d like to speak with an agent. Let me help you get connected or see if I can assist you first.'
        : 'Hello! I\'m your AI assistant. How can I help you today?',
      timestamp: new Date()
    };
    setMessages([welcomeMessage]);
  }, [mode]);

  const handleSendMessage = async (content: string, type: 'text' | 'voice' = 'text') => {
    if (!content.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsTyping(true);

    // Send to AI Context Service
    try {
      const response = await fetch('/api/customer/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          customerId,
          message: content,
          type,
          context: {
            conversationHistory: messages.slice(-5), // Last 5 messages for context
            mode
          }
        })
      });

      const data = await response.json();
      
      if (data.requiresHandoff) {
        onRequestAgent();
      } else {
        // Send via WebSocket for real-time processing
        sendMessage({
          type: 'customer_message',
          data: {
            customerId,
            message: content,
            messageType: type,
            context: data.context
          }
        });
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
    }
  };

  const startVoiceRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;
      
      const audioChunks: BlobPart[] = [];
      
      mediaRecorder.ondataavailable = (event) => {
        audioChunks.push(event.data);
      };
      
      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
        await processVoiceInput(audioBlob);
        stream.getTracks().forEach(track => track.stop());
      };
      
      mediaRecorder.start();
      setIsRecording(true);
    } catch (error) {
      console.error('Failed to start recording:', error);
    }
  };

  const stopVoiceRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };

  const processVoiceInput = async (audioBlob: Blob) => {
    try {
      const formData = new FormData();
      formData.append('audio', audioBlob);
      formData.append('customerId', customerId || 'anonymous');

      const response = await fetch('/api/customer/speech-to-text', {
        method: 'POST',
        body: formData
      });

      const data = await response.json();
      if (data.transcript) {
        await handleSendMessage(data.transcript, 'voice');
      }
    } catch (error) {
      console.error('Failed to process voice input:', error);
    }
  };

  const toggleVideo = async () => {
    if (!isVideoEnabled) {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ 
          video: true, 
          audio: true 
        });
        streamRef.current = stream;
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
        }
        setIsVideoEnabled(true);
      } catch (error) {
        console.error('Failed to enable video:', error);
      }
    } else {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => track.stop());
        streamRef.current = null;
      }
      if (videoRef.current) {
        videoRef.current.srcObject = null;
      }
      setIsVideoEnabled(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage(inputValue);
    }
  };

  return (
    <Card className="h-[600px] flex flex-col">
      <CardHeader className="flex-shrink-0">
        <div className="flex items-center justify-between">
          <CardTitle className="flex items-center gap-2">
            <Button
              variant="ghost"
              size="sm"
              onClick={onBackToSelfService}
              className="mr-2"
            >
              <ArrowLeft className="h-4 w-4" />
            </Button>
            <Bot className="h-5 w-5" />
            {mode === 'handoff' ? 'Agent Connection' : 'AI Assistant'}
          </CardTitle>
          <div className="flex items-center gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={toggleVideo}
              className={isVideoEnabled ? 'bg-green-100' : ''}
            >
              {isVideoEnabled ? <Camera className="h-4 w-4" /> : <CameraOff className="h-4 w-4" />}
            </Button>
            {mode === 'chat' && (
              <Button
                variant="outline"
                size="sm"
                onClick={onRequestAgent}
              >
                <Phone className="h-4 w-4 mr-1" />
                Request Agent
              </Button>
            )}
          </div>
        </div>
        {!isConnected && (
          <div className="text-sm text-amber-600 bg-amber-50 p-2 rounded">
            Connecting to chat service...
          </div>
        )}
      </CardHeader>

      <CardContent className="flex-1 flex flex-col p-0">
        {/* Video Display */}
        {isVideoEnabled && (
          <div className="p-4 border-b">
            <video
              ref={videoRef}
              autoPlay
              muted
              className="w-full max-w-xs rounded-lg"
            />
          </div>
        )}

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[80%] rounded-lg p-3 ${
                  message.type === 'user'
                    ? 'bg-blue-500 text-white'
                    : message.type === 'ai'
                    ? 'bg-gray-100 text-gray-900'
                    : 'bg-yellow-100 text-yellow-800'
                }`}
              >
                <div className="flex items-start gap-2">
                  {message.type === 'user' ? (
                    <User className="h-4 w-4 mt-0.5 flex-shrink-0" />
                  ) : message.type === 'ai' ? (
                    <Bot className="h-4 w-4 mt-0.5 flex-shrink-0" />
                  ) : null}
                  <div className="flex-1">
                    <p className="text-sm">{message.content}</p>
                    <p className="text-xs opacity-70 mt-1">
                      {message.timestamp.toLocaleTimeString()}
                    </p>
                    {message.metadata?.confidence && (
                      <p className="text-xs opacity-70">
                        Confidence: {Math.round(message.metadata.confidence * 100)}%
                      </p>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ))}
          
          {isTyping && (
            <div className="flex justify-start">
              <div className="bg-gray-100 rounded-lg p-3 max-w-[80%]">
                <div className="flex items-center gap-2">
                  <Bot className="h-4 w-4" />
                  <div className="flex space-x-1">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                  </div>
                </div>
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="border-t p-4">
          <div className="flex items-center gap-2">
            <Input
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type your message..."
              disabled={handoffRequested}
              className="flex-1"
            />
            <Button
              onClick={isRecording ? stopVoiceRecording : startVoiceRecording}
              variant="outline"
              size="icon"
              className={isRecording ? 'bg-red-100 text-red-600' : ''}
              disabled={handoffRequested}
            >
              {isRecording ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
            </Button>
            <Button
              onClick={() => handleSendMessage(inputValue)}
              disabled={!inputValue.trim() || handoffRequested}
              size="icon"
            >
              <Send className="h-4 w-4" />
            </Button>
          </div>
          {isRecording && (
            <p className="text-sm text-red-600 mt-2 text-center">
              Recording... Click the microphone to stop
            </p>
          )}
        </div>
      </CardContent>
    </Card>
  );
}