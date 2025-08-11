import { NextRequest, NextResponse } from 'next/server';

export async function POST(request: NextRequest) {
  try {
    const formData = await request.formData();
    const audioFile = formData.get('audio') as File;
    const customerId = formData.get('customerId') as string;

    if (!audioFile) {
      return NextResponse.json(
        { error: 'No audio file provided' },
        { status: 400 }
      );
    }

    // Convert audio file to buffer for processing
    const audioBuffer = await audioFile.arrayBuffer();
    const audioBlob = new Uint8Array(audioBuffer);

    try {
      // In production, this would integrate with Azure Speech Services, Google Speech-to-Text, or similar
      const backendResponse = await fetch('http://localhost:8000/api/speech/transcribe', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/octet-stream',
          'X-Customer-ID': customerId,
        },
        body: audioBlob
      });

      if (backendResponse.ok) {
        const transcriptionData = await backendResponse.json();
        return NextResponse.json({
          success: true,
          transcript: transcriptionData.transcript,
          confidence: transcriptionData.confidence,
          language: transcriptionData.language || 'en-US',
          duration: transcriptionData.duration
        });
      }
    } catch (error) {
      console.warn('Backend speech service not available, using mock transcription:', error);
    }

    // Mock transcription for development
    const mockTranscript = await mockSpeechToText(audioFile);
    
    return NextResponse.json({
      success: true,
      transcript: mockTranscript.transcript,
      confidence: mockTranscript.confidence,
      language: 'en-US',
      duration: mockTranscript.duration,
      mock: true
    });

  } catch (error) {
    console.error('Failed to process speech-to-text:', error);
    return NextResponse.json(
      { error: 'Failed to transcribe audio' },
      { status: 500 }
    );
  }
}

async function mockSpeechToText(audioFile: File) {
  // Mock transcription based on audio file size/duration
  const fileSizeKB = audioFile.size / 1024;
  const estimatedDuration = Math.max(1, Math.round(fileSizeKB / 10)); // Rough estimate
  
  // Mock transcripts based on common customer service scenarios
  const mockTranscripts = [
    "I need help with my account settings",
    "Can you help me with my billing question?",
    "I'm having trouble logging into my account",
    "I want to speak with a human agent please",
    "My service isn't working properly",
    "I need to update my payment information",
    "Can you explain this charge on my bill?",
    "I want to cancel my subscription",
    "How do I reset my password?",
    "I'm not satisfied with the service"
  ];

  // Select transcript based on file characteristics
  const transcriptIndex = Math.floor(fileSizeKB) % mockTranscripts.length;
  const transcript = mockTranscripts[transcriptIndex];
  
  // Simulate processing delay
  await new Promise(resolve => setTimeout(resolve, 1000 + Math.random() * 2000));
  
  return {
    transcript,
    confidence: 0.85 + Math.random() * 0.1, // 85-95% confidence
    duration: estimatedDuration
  };
}

// Helper function to validate audio format
function validateAudioFormat(file: File): boolean {
  const supportedTypes = [
    'audio/wav',
    'audio/mpeg',
    'audio/mp4',
    'audio/ogg',
    'audio/webm'
  ];
  
  return supportedTypes.includes(file.type);
}

// Helper function to get audio metadata
async function getAudioMetadata(file: File) {
  return {
    name: file.name,
    size: file.size,
    type: file.type,
    lastModified: file.lastModified
  };
}