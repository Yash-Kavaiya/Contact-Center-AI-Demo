'use client';

import React, { useState } from 'react';
import { Interaction } from '@/contexts/InteractionContext';
import { Video, VideoOff, Mic, MicOff, Monitor, PhoneOff, Settings, Users } from 'lucide-react';

interface VideoInterfaceProps {
  interaction: Interaction;
}

export default function VideoInterface({ interaction }: VideoInterfaceProps) {
  const [isVideoOn, setIsVideoOn] = useState(true);
  const [isAudioOn, setIsAudioOn] = useState(true);
  const [isScreenSharing, setIsScreenSharing] = useState(false);
  const [callDuration, setCallDuration] = useState(0);

  React.useEffect(() => {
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

  return (
    <div className="h-full flex flex-col bg-black">
      {/* Video Header */}
      <div className="p-4 bg-gray-900 text-white">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-orange-600 rounded-full">
              <Video className="h-5 w-5 text-white" />
            </div>
            <div>
              <h3 className="font-medium">Video Call</h3>
              <p className="text-sm text-gray-300">
                Duration: {formatDuration(callDuration)}
              </p>
            </div>
          </div>
          
          <div className="flex items-center space-x-2">
            <span className="px-2 py-1 bg-green-600 text-white rounded-full text-xs font-medium">
              Live
            </span>
          </div>
        </div>
      </div>

      {/* Video Area */}
      <div className="flex-1 relative bg-gray-900">
        {/* Main Video (Customer) */}
        <div className="w-full h-full bg-gray-800 flex items-center justify-center">
          <div className="text-center text-white">
            <div className="w-24 h-24 bg-orange-600 rounded-full flex items-center justify-center mx-auto mb-4">
              <span className="text-2xl font-bold">JS</span>
            </div>
            <p className="text-lg font-medium">John Smith</p>
            <p className="text-sm text-gray-300">Customer</p>
          </div>
        </div>

        {/* Agent Video (Picture-in-Picture) */}
        <div className="absolute top-4 right-4 w-48 h-36 bg-gray-700 rounded-lg border-2 border-gray-600 flex items-center justify-center">
          <div className="text-center text-white">
            <div className="w-12 h-12 bg-blue-600 rounded-full flex items-center justify-center mx-auto mb-2">
              <span className="text-sm font-bold">AG</span>
            </div>
            <p className="text-xs">You</p>
          </div>
        </div>

        {/* Screen Share Indicator */}
        {isScreenSharing && (
          <div className="absolute top-4 left-4 px-3 py-2 bg-green-600 text-white rounded-lg text-sm font-medium">
            Screen Sharing Active
          </div>
        )}

        {/* Connection Status */}
        <div className="absolute bottom-20 left-4 flex items-center space-x-2 text-white">
          <div className="w-2 h-2 bg-green-400 rounded-full"></div>
          <span className="text-sm">Connection: Excellent</span>
        </div>
      </div>

      {/* Video Controls */}
      <div className="p-4 bg-gray-900">
        <div className="flex items-center justify-center space-x-4">
          <button
            onClick={() => setIsAudioOn(!isAudioOn)}
            className={`p-3 rounded-full transition-colors ${
              isAudioOn 
                ? 'bg-gray-700 text-white hover:bg-gray-600' 
                : 'bg-red-600 text-white hover:bg-red-700'
            }`}
            aria-label={isAudioOn ? 'Mute Audio' : 'Unmute Audio'}
          >
            {isAudioOn ? <Mic className="h-5 w-5" /> : <MicOff className="h-5 w-5" />}
          </button>

          <button
            onClick={() => setIsVideoOn(!isVideoOn)}
            className={`p-3 rounded-full transition-colors ${
              isVideoOn 
                ? 'bg-gray-700 text-white hover:bg-gray-600' 
                : 'bg-red-600 text-white hover:bg-red-700'
            }`}
            aria-label={isVideoOn ? 'Turn Off Video' : 'Turn On Video'}
          >
            {isVideoOn ? <Video className="h-5 w-5" /> : <VideoOff className="h-5 w-5" />}
          </button>

          <button
            onClick={() => setIsScreenSharing(!isScreenSharing)}
            className={`p-3 rounded-full transition-colors ${
              isScreenSharing 
                ? 'bg-green-600 text-white hover:bg-green-700' 
                : 'bg-gray-700 text-white hover:bg-gray-600'
            }`}
            aria-label={isScreenSharing ? 'Stop Screen Share' : 'Start Screen Share'}
          >
            <Monitor className="h-5 w-5" />
          </button>

          <button
            className="p-3 bg-gray-700 text-white rounded-full hover:bg-gray-600 transition-colors"
            aria-label="Settings"
          >
            <Settings className="h-5 w-5" />
          </button>

          <button
            className="p-3 bg-gray-700 text-white rounded-full hover:bg-gray-600 transition-colors"
            aria-label="Add Participant"
          >
            <Users className="h-5 w-5" />
          </button>

          <button
            className="p-3 bg-red-600 text-white rounded-full hover:bg-red-700 transition-colors"
            aria-label="End Call"
          >
            <PhoneOff className="h-5 w-5" />
          </button>
        </div>

        {/* Additional Controls */}
        <div className="mt-4 flex justify-center space-x-2">
          <button className="px-3 py-2 text-sm bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors">
            Record
          </button>
          <button className="px-3 py-2 text-sm bg-purple-600 text-white rounded hover:bg-purple-700 transition-colors">
            Chat
          </button>
          <button className="px-3 py-2 text-sm bg-green-600 text-white rounded hover:bg-green-700 transition-colors">
            Transfer
          </button>
        </div>
      </div>
    </div>
  );
}