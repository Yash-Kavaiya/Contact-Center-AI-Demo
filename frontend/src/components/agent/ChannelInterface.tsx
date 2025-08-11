'use client';

import React from 'react';
import { Interaction } from '@/contexts/InteractionContext';
import VoiceInterface from './channels/VoiceInterface';
import EmailInterface from './channels/EmailInterface';
import ChatInterface from './channels/ChatInterface';
import VideoInterface from './channels/VideoInterface';
import MessagingInterface from './channels/MessagingInterface';

interface ChannelInterfaceProps {
  interaction: Interaction;
}

export default function ChannelInterface({ interaction }: ChannelInterfaceProps) {
  switch (interaction.channel) {
    case 'voice':
      return <VoiceInterface interaction={interaction} />;
    case 'email':
      return <EmailInterface interaction={interaction} />;
    case 'chat':
      return <ChatInterface interaction={interaction} />;
    case 'video':
      return <VideoInterface interaction={interaction} />;
    case 'messaging':
      return <MessagingInterface interaction={interaction} />;
    default:
      return (
        <div className="h-full flex items-center justify-center">
          <p className="text-gray-500">Unsupported channel: {interaction.channel}</p>
        </div>
      );
  }
}