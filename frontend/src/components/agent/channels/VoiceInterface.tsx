'use client';

import React, { useState, useEffect } from 'react';
import { Interaction, useInteraction } from '@/contexts/InteractionContext';
import { Phone, PhoneOff, Mic, MicOff, Volume2, VolumeX, Pause, Play } from 'lucide-react';

interface VoiceInterfaceProps {
  interaction: Interaction;
}

export default function VoiceInterface({ interaction }: VoiceInterfaceProps) {
  const { dispatch } = useInteraction();
  const [isOnHold, setIsOnHold] = useState(interaction.status === 'hold');
  const [isMuted, setIsMuted] = useState(false);
  const [isRecording, setIsRecording] = useState(true);
  const [callDuration, setCallDuration] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      if (interaction.status === 'active') {
        setCallDuration(prev => prev + 1);
      }
    }, 1000);

    return () => clearInterval(timer);
  }, [interaction.status]);

  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  const handleHold = () => {
    const newStatus = isOnHold ? 'active' : 'hold';
    setIsOnHold(!isOnHold);
    dispatch({
      type: 'UPDATE_INTERACTION',
      payload: { ...interaction, status: newStatus }
    });
  };

  const handleEndCall = () => {
    dispatch({
      type: 'UPDATE_INTERACTION',
      payload: { ...interaction, status: 'completed' }
    });
  };

  const handleMute = () => {
    setIsMuted(!isMuted);
  };

  const handleRecording = () => {
    setIsRecording(!isRecording);
  };

  return (
    <div className="h-full flex flex-col bg-white">
      {/* Call Header */}
      <div className="p-4 border-b border-gray-200 bg-blue-50">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-blue-100 rounded-full">
              <Phone className="h-5 w-5 text-blue-600" />
            </div>
            <div>
              <h3 className="font-medium text-gray-900">Voice Call</h3>
              <p className="text-sm text-gray-600">
                Duration: {formatDuration(callDuration)}
              </p>
            </div>
          </div>
          
          <div className="flex items-center space-x-2">
            <span className={`px-2 py-1 rounded-full text-xs font-medium ${
              interaction.status === 'active' 
                ? 'bg-green-100 text-green-800' 
                : 'bg-yellow-100 text-yellow-800'
            }`}>
              {interaction.status === 'active' ? 'Live' : 'On Hold'}
            </span>
          </div>
        </div>
      </div>

      {/* Call Controls */}
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-center space-x-4">
          <button
            onClick={handleMute}
            className={`p-3 rounded-full transition-colors ${
              isMuted 
                ? 'bg-red-100 text-red-600 hover:bg-red-200' 
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
            aria-label={isMuted ? 'Unmute' : 'Mute'}
          >
            {isMuted ? <MicOff className="h-5 w-5" /> : <Mic className="h-5 w-5" />}
          </button>

          <button
            onClick={handleHold}
            className={`p-3 rounded-full transition-colors ${
              isOnHold 
                ? 'bg-yellow-100 text-yellow-600 hover:bg-yellow-200' 
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
            aria-label={isOnHold ? 'Resume' : 'Hold'}
          >
            {isOnHold ? <Play className="h-5 w-5" /> : <Pause className="h-5 w-5" />}
          </button>

          <button
            onClick={handleRecording}
            className={`p-3 rounded-full transition-colors ${
              isRecording 
                ? 'bg-red-100 text-red-600 hover:bg-red-200' 
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
            aria-label={isRecording ? 'Stop Recording' : 'Start Recording'}
          >
            {isRecording ? <Volume2 className="h-5 w-5" /> : <VolumeX className="h-5 w-5" />}
          </button>

          <button
            onClick={handleEndCall}
            className="p-3 bg-red-500 text-white rounded-full hover:bg-red-600 transition-colors"
            aria-label="End Call"
          >
            <PhoneOff className="h-5 w-5" />
          </button>
        </div>
      </div>

      {/* Live Transcript */}
      <div className="flex-1 p-4 overflow-y-auto">
        <div className="space-y-3">
          <div className="flex items-center space-x-2 mb-4">
            <div className="w-2 h-2 bg-red-500 rounded-full animate-pulse"></div>
            <span className="text-sm font-medium text-gray-700">Live Transcript</span>
          </div>
          
          {interaction.transcript.length > 0 ? (
            interaction.transcript.map((message, index) => (
              <div key={index} className="p-3 bg-gray-50 rounded-lg">
                <p className="text-sm text-gray-800">{message}</p>
                <span className="text-xs text-gray-500 mt-1 block">
                  {new Date().toLocaleTimeString()}
                </span>
              </div>
            ))
          ) : (
            <div className="text-center py-8">
              <p className="text-gray-500">Transcript will appear here as the conversation progresses...</p>
            </div>
          )}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="p-4 border-t border-gray-200 bg-gray-50">
        <div className="flex space-x-2">
          <button className="px-3 py-2 text-sm bg-blue-100 text-blue-700 rounded hover:bg-blue-200 transition-colors">
            Transfer
          </button>
          <button className="px-3 py-2 text-sm bg-green-100 text-green-700 rounded hover:bg-green-200 transition-colors">
            Conference
          </button>
          <button className="px-3 py-2 text-sm bg-purple-100 text-purple-700 rounded hover:bg-purple-200 transition-colors">
            Notes
          </button>
        </div>
      </div>
    </div>
  );
}