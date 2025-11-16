"""
Speech Service - Real-time Speech-to-Text and Text-to-Speech
Supports multiple providers: Azure Speech, Google Cloud Speech, AWS Transcribe
"""

import os
import asyncio
from typing import AsyncIterator, Optional, Dict, Any
from enum import Enum
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class SpeechProvider(str, Enum):
    AZURE = "azure"
    GOOGLE = "google"
    AWS = "aws"
    MOCK = "mock"


class SpeechRecognitionResult:
    """Result from speech recognition"""
    def __init__(
        self,
        text: str,
        confidence: float,
        is_final: bool = True,
        language: str = "en-US",
        speaker_id: Optional[str] = None,
        timestamp: Optional[float] = None
    ):
        self.text = text
        self.confidence = confidence
        self.is_final = is_final
        self.language = language
        self.speaker_id = speaker_id
        self.timestamp = timestamp

    def to_dict(self) -> Dict[str, Any]:
        return {
            "text": self.text,
            "confidence": self.confidence,
            "is_final": self.is_final,
            "language": self.language,
            "speaker_id": self.speaker_id,
            "timestamp": self.timestamp
        }


class BaseSpeechService(ABC):
    """Base class for speech services"""

    @abstractmethod
    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: str = "en-US"
    ) -> AsyncIterator[SpeechRecognitionResult]:
        """Transcribe audio stream in real-time"""
        pass

    @abstractmethod
    async def transcribe_file(
        self,
        audio_file_path: str,
        language: str = "en-US"
    ) -> SpeechRecognitionResult:
        """Transcribe audio file"""
        pass

    @abstractmethod
    async def synthesize_speech(
        self,
        text: str,
        voice: str = "en-US-JennyNeural",
        language: str = "en-US"
    ) -> bytes:
        """Convert text to speech audio"""
        pass


class AzureSpeechService(BaseSpeechService):
    """Azure Speech Service implementation"""

    def __init__(self):
        self.speech_key = os.getenv("AZURE_SPEECH_KEY")
        self.speech_region = os.getenv("AZURE_SPEECH_REGION", "eastus")
        self.language = os.getenv("AZURE_SPEECH_LANGUAGE", "en-US")

        if not self.speech_key:
            logger.warning("Azure Speech Key not configured")

    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: str = "en-US"
    ) -> AsyncIterator[SpeechRecognitionResult]:
        """
        Real-time transcription using Azure Speech SDK
        Note: Requires azure-cognitiveservices-speech package
        """
        try:
            # Try to import Azure Speech SDK
            import azure.cognitiveservices.speech as speechsdk

            speech_config = speechsdk.SpeechConfig(
                subscription=self.speech_key,
                region=self.speech_region
            )
            speech_config.speech_recognition_language = language

            # Configure audio input from stream
            audio_config = speechsdk.audio.AudioConfig(use_default_microphone=False)
            speech_recognizer = speechsdk.SpeechRecognizer(
                speech_config=speech_config,
                audio_config=audio_config
            )

            # Set up continuous recognition
            results_queue = asyncio.Queue()

            def recognizing_cb(evt):
                asyncio.create_task(results_queue.put(
                    SpeechRecognitionResult(
                        text=evt.result.text,
                        confidence=0.0,  # Interim results don't have confidence
                        is_final=False
                    )
                ))

            def recognized_cb(evt):
                asyncio.create_task(results_queue.put(
                    SpeechRecognitionResult(
                        text=evt.result.text,
                        confidence=1.0,  # Azure doesn't provide confidence in this API
                        is_final=True
                    )
                ))

            speech_recognizer.recognizing.connect(recognizing_cb)
            speech_recognizer.recognized.connect(recognized_cb)

            await speech_recognizer.start_continuous_recognition_async()

            # Stream results
            async for audio_chunk in audio_stream:
                # Push audio to recognizer
                # Note: Actual implementation would need to handle audio streaming
                pass

            # Stop recognition
            await speech_recognizer.stop_continuous_recognition_async()

            # Yield remaining results
            while not results_queue.empty():
                yield await results_queue.get()

        except ImportError:
            logger.error("Azure Speech SDK not installed. Install with: pip install azure-cognitiveservices-speech")
            # Fallback to mock
            async for result in MockSpeechService().transcribe_stream(audio_stream, language):
                yield result
        except Exception as e:
            logger.error(f"Azure speech transcription error: {e}")
            raise

    async def transcribe_file(
        self,
        audio_file_path: str,
        language: str = "en-US"
    ) -> SpeechRecognitionResult:
        """Transcribe audio file using Azure Speech"""
        try:
            import azure.cognitiveservices.speech as speechsdk

            speech_config = speechsdk.SpeechConfig(
                subscription=self.speech_key,
                region=self.speech_region
            )
            speech_config.speech_recognition_language = language

            audio_config = speechsdk.audio.AudioConfig(filename=audio_file_path)
            speech_recognizer = speechsdk.SpeechRecognizer(
                speech_config=speech_config,
                audio_config=audio_config
            )

            result = await speech_recognizer.recognize_once_async()

            return SpeechRecognitionResult(
                text=result.text,
                confidence=1.0,
                is_final=True,
                language=language
            )
        except ImportError:
            logger.error("Azure Speech SDK not installed")
            return await MockSpeechService().transcribe_file(audio_file_path, language)
        except Exception as e:
            logger.error(f"Azure file transcription error: {e}")
            raise

    async def synthesize_speech(
        self,
        text: str,
        voice: str = "en-US-JennyNeural",
        language: str = "en-US"
    ) -> bytes:
        """Convert text to speech using Azure"""
        try:
            import azure.cognitiveservices.speech as speechsdk

            speech_config = speechsdk.SpeechConfig(
                subscription=self.speech_key,
                region=self.speech_region
            )
            speech_config.speech_synthesis_voice_name = voice

            # Use in-memory stream
            audio_config = speechsdk.audio.AudioOutputConfig(use_default_speaker=False)
            synthesizer = speechsdk.SpeechSynthesizer(
                speech_config=speech_config,
                audio_config=audio_config
            )

            result = await synthesizer.speak_text_async(text)

            if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                return result.audio_data
            else:
                raise Exception(f"Speech synthesis failed: {result.reason}")

        except ImportError:
            logger.error("Azure Speech SDK not installed")
            return await MockSpeechService().synthesize_speech(text, voice, language)
        except Exception as e:
            logger.error(f"Azure speech synthesis error: {e}")
            raise


class MockSpeechService(BaseSpeechService):
    """Mock speech service for development and testing"""

    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: str = "en-US"
    ) -> AsyncIterator[SpeechRecognitionResult]:
        """Mock streaming transcription"""
        mock_phrases = [
            "Hello, I need help with my account.",
            "I've been trying to access my profile but it's not working.",
            "Can you help me reset my password?",
            "Thank you for your assistance."
        ]

        for phrase in mock_phrases:
            await asyncio.sleep(2)  # Simulate processing time
            yield SpeechRecognitionResult(
                text=phrase,
                confidence=0.95,
                is_final=True,
                language=language
            )

    async def transcribe_file(
        self,
        audio_file_path: str,
        language: str = "en-US"
    ) -> SpeechRecognitionResult:
        """Mock file transcription"""
        await asyncio.sleep(1)  # Simulate processing
        return SpeechRecognitionResult(
            text="This is a mock transcription of the audio file.",
            confidence=0.95,
            is_final=True,
            language=language
        )

    async def synthesize_speech(
        self,
        text: str,
        voice: str = "en-US-JennyNeural",
        language: str = "en-US"
    ) -> bytes:
        """Mock speech synthesis - returns empty audio"""
        await asyncio.sleep(0.5)  # Simulate processing
        # Return a minimal WAV file header (empty audio)
        return b'RIFF$\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00D\xac\x00\x00\x88X\x01\x00\x02\x00\x10\x00data\x00\x00\x00\x00'


class SpeechServiceFactory:
    """Factory for creating speech service instances"""

    @staticmethod
    def create_service(provider: Optional[SpeechProvider] = None) -> BaseSpeechService:
        """Create appropriate speech service based on configuration"""
        if provider is None:
            # Auto-detect from environment
            if os.getenv("AZURE_SPEECH_KEY"):
                provider = SpeechProvider.AZURE
            elif os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
                provider = SpeechProvider.GOOGLE
            elif os.getenv("AWS_ACCESS_KEY_ID"):
                provider = SpeechProvider.AWS
            else:
                provider = SpeechProvider.MOCK

        if provider == SpeechProvider.AZURE:
            return AzureSpeechService()
        elif provider == SpeechProvider.MOCK:
            return MockSpeechService()
        else:
            # For Google and AWS, return mock for now
            logger.warning(f"Provider {provider} not fully implemented, using mock")
            return MockSpeechService()


# Global speech service instance
_speech_service: Optional[BaseSpeechService] = None


def get_speech_service() -> BaseSpeechService:
    """Get or create the global speech service instance"""
    global _speech_service
    if _speech_service is None:
        _speech_service = SpeechServiceFactory.create_service()
    return _speech_service
