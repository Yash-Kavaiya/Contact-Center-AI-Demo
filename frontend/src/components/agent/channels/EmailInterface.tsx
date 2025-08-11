'use client';

import React, { useState } from 'react';
import { Interaction } from '@/contexts/InteractionContext';
import { Mail, Reply, ReplyAll, Forward, Archive, Trash2, Star, Paperclip, Bold, Italic, Underline, Link } from 'lucide-react';

interface EmailInterfaceProps {
  interaction: Interaction;
}

interface EmailMessage {
  id: string;
  from: string;
  to: string;
  subject: string;
  body: string;
  timestamp: Date;
  attachments?: string[];
}

export default function EmailInterface({ interaction }: EmailInterfaceProps) {
  const [isReplying, setIsReplying] = useState(false);
  const [replyMessage, setReplyMessage] = useState('');
  
  // Mock email data
  const email: EmailMessage = {
    id: '1',
    from: 'customer@example.com',
    to: 'support@company.com',
    subject: 'Issue with Recent Order #ORD-12345',
    body: `Dear Support Team,

I hope this email finds you well. I am writing to report an issue with my recent order #ORD-12345 that I placed on your website last week.

The problem is that I received the wrong item. I ordered a blue sweater in size Medium, but I received a red sweater in size Large instead. This is quite disappointing as the item was intended as a gift.

Could you please help me resolve this issue? I would like to exchange the item for the correct one, or if that's not possible, I would appreciate a full refund.

I have attached photos of the item I received for your reference.

Thank you for your time and assistance. I look forward to hearing from you soon.

Best regards,
John Smith
Customer ID: CUST-789123`,
    timestamp: new Date(Date.now() - 3600000),
    attachments: ['photo1.jpg', 'photo2.jpg']
  };

  const handleReply = () => {
    setIsReplying(true);
    setReplyMessage(`Dear ${email.from.split('@')[0]},

Thank you for contacting us regarding your order #ORD-12345.

`);
  };

  const handleSendReply = () => {
    // Handle sending reply
    console.log('Sending reply:', replyMessage);
    setIsReplying(false);
    setReplyMessage('');
  };

  const formatDate = (date: Date) => {
    return date.toLocaleDateString() + ' at ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="h-full flex flex-col bg-white">
      {/* Email Header */}
      <div className="p-4 border-b border-gray-200 bg-green-50">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-green-100 rounded-full">
              <Mail className="h-5 w-5 text-green-600" />
            </div>
            <div>
              <h3 className="font-medium text-gray-900">Email Support</h3>
              <p className="text-sm text-gray-600">Inbox</p>
            </div>
          </div>
          
          <div className="flex items-center space-x-2">
            <button className="p-2 hover:bg-green-100 rounded-full transition-colors" title="Star">
              <Star className="h-4 w-4 text-gray-600" />
            </button>
            <button className="p-2 hover:bg-green-100 rounded-full transition-colors" title="Archive">
              <Archive className="h-4 w-4 text-gray-600" />
            </button>
            <button className="p-2 hover:bg-green-100 rounded-full transition-colors" title="Delete">
              <Trash2 className="h-4 w-4 text-gray-600" />
            </button>
          </div>
        </div>
      </div>

      {/* Email Content */}
      <div className="flex-1 overflow-y-auto">
        {!isReplying ? (
          <div className="p-6">
            {/* Email Header Info */}
            <div className="mb-6 p-4 bg-gray-50 rounded-lg">
              <div className="flex items-start justify-between mb-2">
                <div>
                  <h2 className="text-lg font-semibold text-gray-900">{email.subject}</h2>
                  <p className="text-sm text-gray-600 mt-1">
                    From: <span className="font-medium">{email.from}</span>
                  </p>
                  <p className="text-sm text-gray-600">
                    To: <span className="font-medium">{email.to}</span>
                  </p>
                  <p className="text-sm text-gray-500 mt-1">{formatDate(email.timestamp)}</p>
                </div>
              </div>
              
              {email.attachments && email.attachments.length > 0 && (
                <div className="mt-3">
                  <p className="text-sm font-medium text-gray-700 mb-2">Attachments:</p>
                  <div className="flex space-x-2">
                    {email.attachments.map((attachment, index) => (
                      <div key={index} className="flex items-center space-x-1 px-2 py-1 bg-white rounded border">
                        <Paperclip className="h-3 w-3 text-gray-400" />
                        <span className="text-xs text-gray-600">{attachment}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Email Body */}
            <div className="prose max-w-none">
              <div className="whitespace-pre-wrap text-gray-800 leading-relaxed">
                {email.body}
              </div>
            </div>

            {/* Action Buttons */}
            <div className="mt-8 flex space-x-3">
              <button
                onClick={handleReply}
                className="flex items-center space-x-2 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
              >
                <Reply className="h-4 w-4" />
                <span>Reply</span>
              </button>
              <button className="flex items-center space-x-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors">
                <ReplyAll className="h-4 w-4" />
                <span>Reply All</span>
              </button>
              <button className="flex items-center space-x-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors">
                <Forward className="h-4 w-4" />
                <span>Forward</span>
              </button>
            </div>
          </div>
        ) : (
          <div className="p-6">
            {/* Reply Header */}
            <div className="mb-4">
              <h3 className="text-lg font-semibold text-gray-900">Reply to: {email.subject}</h3>
              <p className="text-sm text-gray-600">To: {email.from}</p>
            </div>

            {/* Reply Toolbar */}
            <div className="mb-4 flex items-center space-x-2 p-2 bg-gray-50 rounded-lg">
              <button className="p-2 hover:bg-gray-200 rounded transition-colors" title="Bold">
                <Bold className="h-4 w-4 text-gray-600" />
              </button>
              <button className="p-2 hover:bg-gray-200 rounded transition-colors" title="Italic">
                <Italic className="h-4 w-4 text-gray-600" />
              </button>
              <button className="p-2 hover:bg-gray-200 rounded transition-colors" title="Underline">
                <Underline className="h-4 w-4 text-gray-600" />
              </button>
              <div className="w-px h-6 bg-gray-300"></div>
              <button className="p-2 hover:bg-gray-200 rounded transition-colors" title="Link">
                <Link className="h-4 w-4 text-gray-600" />
              </button>
              <button className="p-2 hover:bg-gray-200 rounded transition-colors" title="Attach">
                <Paperclip className="h-4 w-4 text-gray-600" />
              </button>
            </div>

            {/* Reply Text Area */}
            <textarea
              value={replyMessage}
              onChange={(e) => setReplyMessage(e.target.value)}
              className="w-full h-64 p-4 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="Type your reply..."
            />

            {/* Reply Actions */}
            <div className="mt-4 flex items-center justify-between">
              <div className="flex space-x-2">
                <button
                  onClick={handleSendReply}
                  className="px-6 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
                >
                  Send Reply
                </button>
                <button
                  onClick={() => setIsReplying(false)}
                  className="px-6 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors"
                >
                  Cancel
                </button>
              </div>
              
              <div className="flex space-x-2">
                <button className="px-3 py-2 text-sm bg-gray-100 text-gray-700 rounded hover:bg-gray-200 transition-colors">
                  Save Draft
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}