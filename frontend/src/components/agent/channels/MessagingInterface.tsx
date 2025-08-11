'use client';

import React, { useState } from 'react';
import { Interaction } from '@/contexts/InteractionContext';
import { MessageCircle, Send, Image, Paperclip, Phone, Video, MoreHorizontal } from 'lucide-react';

interface MessagingInterfaceProps {
  interaction: Interaction;
}

interface Message {
  id: string;
  sender: 'customer' | 'agent';
  content: string;
  timestamp: Date;
  type: 'text' | 'image' | 'file';
  status?: 'sent' | 'delivered' | 'read';
}

export default function MessagingInterface({ interaction }: MessagingInterfaceProps) {
  const [message, setMessage] = useState('');
  const [messages] = useState<Message[]>([
    {
      id: '1',
      sender: 'customer',
      content: 'Hello! I have a question about my account',
      timestamp: new Date(Date.now() - 600000),
      type: 'text',
      status: 'read'
    },
    {
      id: '2',
      sender: 'agent',
      content: 'Hi there! I\'d be happy to help you with your account. What specific question do you have?',
      timestamp: new Date(Date.now() - 540000),
      type: 'text',
      status: 'read'
    },
    {
      id: '3',
      sender: 'customer',
      content: 'I can\'t seem to update my billing information. The page keeps showing an error.',
      timestamp: new Date(Date.now() - 480000),
      type: 'text',
      status: 'read'
    },
    {
      id: '4',
      sender: 'customer',
      content: 'Here\'s a screenshot of the error I\'m seeing',
      timestamp: new Date(Date.now() - 420000),
      type: 'image',
      status: 'read'
    }
  ]);

  const handleSendMessage = () => {
    if (message.trim()) {
      // Handle sending message
      console.log('Sending message:', message);
      setMessage('');
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  const getStatusIcon = (status?: string) => {
    switch (status) {
      case 'sent':
        return '✓';
      case 'delivered':
        return '✓✓';
      case 'read':
        return '✓✓';
      default:
        return '';
    }
  };

  return (
    <div className="h-full flex flex-col bg-white">
      {/* Messaging Header */}
      <div className="p-4 border-b border-gray-200 bg-pink-50">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-pink-100 rounded-full">
              <MessageCircle className="h-5 w-5 text-pink-600" />
            </div>
            <div>
              <h3 className="font-medium text-gray-900">WhatsApp Business</h3>
              <p className="text-sm text-gray-600">+1 (555) 123-4567</p>
            </div>
          </div>
          
          <div className="flex items-center space-x-2">
            <button className="p-2 hover:bg-pink-100 rounded-full transition-colors" title="Voice Call">
              <Phone className="h-4 w-4 text-gray-600" />
            </button>
            <button className="p-2 hover:bg-pink-100 rounded-full transition-colors" title="Video Call">
              <Video className="h-4 w-4 text-gray-600" />
            </button>
            <button className="p-2 hover:bg-pink-100 rounded-full transition-colors" title="More Options">
              <MoreHorizontal className="h-4 w-4 text-gray-600" />
            </button>
          </div>
        </div>
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex ${msg.sender === 'agent' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg relative ${
                msg.sender === 'agent'
                  ? 'bg-green-500 text-white'
                  : 'bg-white text-gray-900 border border-gray-200'
              }`}
            >
              {msg.type === 'image' ? (
                <div>
                  <div className="w-48 h-32 bg-gray-200 rounded-lg mb-2 flex items-center justify-center">
                    <Image className="h-8 w-8 text-gray-400" />
                  </div>
                  <p className="text-sm">{msg.content}</p>
                </div>
              ) : (
                <p className="text-sm">{msg.content}</p>
              )}
              
              <div className={`flex items-center justify-end space-x-1 mt-1 ${
                msg.sender === 'agent' ? 'text-green-100' : 'text-gray-500'
              }`}>
                <span className="text-xs">{formatTime(msg.timestamp)}</span>
                {msg.sender === 'agent' && (
                  <span className={`text-xs ${
                    msg.status === 'read' ? 'text-blue-200' : 'text-green-200'
                  }`}>
                    {getStatusIcon(msg.status)}
                  </span>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Message Input */}
      <div className="p-4 border-t border-gray-200 bg-white">
        <div className="flex items-end space-x-2">
          <div className="flex space-x-2">
            <button className="p-2 hover:bg-gray-100 rounded-full transition-colors" title="Attach Image">
              <Image className="h-5 w-5 text-gray-400" />
            </button>
            <button className="p-2 hover:bg-gray-100 rounded-full transition-colors" title="Attach File">
              <Paperclip className="h-5 w-5 text-gray-400" />
            </button>
          </div>
          
          <div className="flex-1">
            <textarea
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type a message..."
              className="w-full p-3 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-green-500 focus:border-transparent"
              rows={1}
              style={{ minHeight: '44px', maxHeight: '120px' }}
            />
          </div>
          
          <button
            onClick={handleSendMessage}
            disabled={!message.trim()}
            className="p-3 bg-green-500 text-white rounded-full hover:bg-green-600 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
          >
            <Send className="h-4 w-4" />
          </button>
        </div>
        
        {/* Quick Actions */}
        <div className="mt-3 flex flex-wrap gap-2">
          <button 
            onClick={() => setMessage('Thank you for reaching out! How can I assist you today?')}
            className="px-3 py-1 text-sm bg-green-100 text-green-700 rounded-full hover:bg-green-200 transition-colors"
          >
            Greeting
          </button>
          <button 
            onClick={() => setMessage('I understand your concern. Let me help you resolve this issue.')}
            className="px-3 py-1 text-sm bg-blue-100 text-blue-700 rounded-full hover:bg-blue-200 transition-colors"
          >
            Acknowledge
          </button>
          <button 
            onClick={() => setMessage('Is there anything else I can help you with?')}
            className="px-3 py-1 text-sm bg-purple-100 text-purple-700 rounded-full hover:bg-purple-200 transition-colors"
          >
            Follow-up
          </button>
        </div>
      </div>
    </div>
  );
}