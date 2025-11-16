"""
Sentiment Analysis Service - Real-time emotional state detection
Supports text and voice-based sentiment analysis with escalation detection
"""

import os
import re
from typing import Dict, List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class EmotionType(str, Enum):
    """Emotion types"""
    CALM = "calm"
    FRUSTRATED = "frustrated"
    ANGRY = "angry"
    SATISFIED = "satisfied"
    CONFUSED = "confused"
    EXCITED = "excited"
    ANXIOUS = "anxious"
    NEUTRAL = "neutral"


@dataclass
class SentimentResult:
    """Sentiment analysis result"""
    sentiment_score: float  # -1.0 (negative) to 1.0 (positive)
    emotion: EmotionType
    confidence: float  # 0.0 to 1.0
    escalation_risk: float  # 0.0 to 1.0
    key_phrases: List[str]
    triggers_detected: List[str]
    timestamp: datetime = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()

    def to_dict(self) -> Dict:
        return {
            "sentiment_score": self.sentiment_score,
            "emotion": self.emotion.value,
            "confidence": self.confidence,
            "escalation_risk": self.escalation_risk,
            "key_phrases": self.key_phrases,
            "triggers_detected": self.triggers_detected,
            "timestamp": self.timestamp.isoformat()
        }


class SentimentAnalyzer:
    """
    Advanced sentiment analyzer with emotion detection and escalation prediction
    Uses a combination of rule-based and pattern matching approaches
    """

    # Emotion keywords and patterns
    EMOTION_KEYWORDS = {
        EmotionType.ANGRY: [
            "angry", "furious", "outraged", "livid", "mad", "rage", "irate",
            "unacceptable", "disgusting", "terrible", "worst", "horrible"
        ],
        EmotionType.FRUSTRATED: [
            "frustrated", "annoying", "annoyed", "irritated", "bothered",
            "disappointed", "disappointing", "unhappy", "upset"
        ],
        EmotionType.CONFUSED: [
            "confused", "don't understand", "unclear", "lost", "what do you mean",
            "i don't get it", "makes no sense", "confusing"
        ],
        EmotionType.SATISFIED: [
            "satisfied", "happy", "pleased", "great", "excellent", "wonderful",
            "fantastic", "amazing", "perfect", "thank you", "appreciate"
        ],
        EmotionType.EXCITED: [
            "excited", "awesome", "love it", "brilliant", "outstanding",
            "incredible", "phenomenal"
        ],
        EmotionType.ANXIOUS: [
            "worried", "concerned", "nervous", "anxious", "urgent", "asap",
            "emergency", "critical", "important"
        ]
    }

    # Escalation trigger words
    ESCALATION_TRIGGERS = [
        "lawsuit", "lawyer", "attorney", "sue", "legal action",
        "manager", "supervisor", "complaint", "report you",
        "cancel", "unsubscribe", "close my account",
        "social media", "twitter", "facebook", "review",
        "ridiculous", "incompetent", "useless", "waste of time"
    ]

    # Negative intensifiers
    INTENSIFIERS = [
        "very", "extremely", "absolutely", "completely", "totally",
        "really", "seriously", "incredibly"
    ]

    def __init__(self):
        self.confidence_threshold = float(os.getenv("SENTIMENT_CONFIDENCE_THRESHOLD", "0.7"))

    def analyze_text(self, text: str) -> SentimentResult:
        """
        Analyze sentiment from text
        """
        if not text or not text.strip():
            return SentimentResult(
                sentiment_score=0.0,
                emotion=EmotionType.NEUTRAL,
                confidence=1.0,
                escalation_risk=0.0,
                key_phrases=[],
                triggers_detected=[]
            )

        text_lower = text.lower()

        # Detect emotion
        emotion, emotion_confidence = self._detect_emotion(text_lower)

        # Calculate sentiment score
        sentiment_score = self._calculate_sentiment_score(text_lower, emotion)

        # Detect escalation risk
        escalation_risk, triggers = self._detect_escalation_risk(text_lower)

        # Extract key phrases
        key_phrases = self._extract_key_phrases(text)

        # Calculate overall confidence
        confidence = self._calculate_confidence(text, emotion_confidence)

        return SentimentResult(
            sentiment_score=sentiment_score,
            emotion=emotion,
            confidence=confidence,
            escalation_risk=escalation_risk,
            key_phrases=key_phrases,
            triggers_detected=triggers
        )

    def analyze_conversation(self, messages: List[Dict[str, str]]) -> Dict:
        """
        Analyze sentiment across a conversation
        Returns aggregated metrics and emotional journey
        """
        if not messages:
            return {
                "overall_sentiment": 0.0,
                "dominant_emotion": EmotionType.NEUTRAL.value,
                "escalation_trend": "stable",
                "emotional_journey": [],
                "risk_level": "low"
            }

        results = []
        for msg in messages:
            text = msg.get("text", "")
            speaker = msg.get("speaker", "unknown")

            if speaker == "customer":  # Only analyze customer messages
                result = self.analyze_text(text)
                results.append(result)

        if not results:
            return {
                "overall_sentiment": 0.0,
                "dominant_emotion": EmotionType.NEUTRAL.value,
                "escalation_trend": "stable",
                "emotional_journey": [],
                "risk_level": "low"
            }

        # Calculate aggregated metrics
        avg_sentiment = sum(r.sentiment_score for r in results) / len(results)
        avg_escalation = sum(r.escalation_risk for r in results) / len(results)

        # Determine dominant emotion
        emotion_counts = {}
        for result in results:
            emotion_counts[result.emotion] = emotion_counts.get(result.emotion, 0) + 1
        dominant_emotion = max(emotion_counts, key=emotion_counts.get)

        # Detect escalation trend
        escalation_trend = self._detect_escalation_trend(results)

        # Build emotional journey
        emotional_journey = [
            {
                "timestamp": r.timestamp.isoformat(),
                "emotion": r.emotion.value,
                "sentiment": r.sentiment_score,
                "escalation_risk": r.escalation_risk
            }
            for r in results
        ]

        # Calculate risk level
        risk_level = self._calculate_risk_level(avg_escalation, escalation_trend)

        return {
            "overall_sentiment": avg_sentiment,
            "dominant_emotion": dominant_emotion.value,
            "escalation_trend": escalation_trend,
            "emotional_journey": emotional_journey,
            "risk_level": risk_level,
            "average_escalation_risk": avg_escalation,
            "total_triggers": sum(len(r.triggers_detected) for r in results)
        }

    def _detect_emotion(self, text: str) -> Tuple[EmotionType, float]:
        """Detect primary emotion and confidence"""
        emotion_scores = {}

        for emotion, keywords in self.EMOTION_KEYWORDS.items():
            score = 0
            for keyword in keywords:
                if keyword in text:
                    # Check for intensifiers
                    intensifier_found = any(
                        intensifier in text[:text.index(keyword)]
                        for intensifier in self.INTENSIFIERS
                        if keyword in text
                    )
                    score += 2 if intensifier_found else 1

            if score > 0:
                emotion_scores[emotion] = score

        if not emotion_scores:
            return EmotionType.CALM, 0.5

        # Get emotion with highest score
        dominant_emotion = max(emotion_scores, key=emotion_scores.get)
        max_score = emotion_scores[dominant_emotion]

        # Calculate confidence based on score strength
        confidence = min(0.5 + (max_score * 0.1), 0.95)

        return dominant_emotion, confidence

    def _calculate_sentiment_score(self, text: str, emotion: EmotionType) -> float:
        """Calculate sentiment score from -1.0 to 1.0"""
        # Base score from emotion
        emotion_scores = {
            EmotionType.ANGRY: -0.9,
            EmotionType.FRUSTRATED: -0.6,
            EmotionType.CONFUSED: -0.3,
            EmotionType.ANXIOUS: -0.4,
            EmotionType.NEUTRAL: 0.0,
            EmotionType.CALM: 0.5,
            EmotionType.SATISFIED: 0.8,
            EmotionType.EXCITED: 0.9
        }

        base_score = emotion_scores.get(emotion, 0.0)

        # Adjust based on negations
        negation_patterns = ["not", "no", "never", "don't", "doesn't", "didn't", "won't"]
        negation_count = sum(1 for pattern in negation_patterns if pattern in text)

        # Negations flip sentiment
        if negation_count > 0:
            base_score *= -0.5

        return max(-1.0, min(1.0, base_score))

    def _detect_escalation_risk(self, text: str) -> Tuple[float, List[str]]:
        """Detect escalation risk and trigger words"""
        triggers_found = []

        for trigger in self.ESCALATION_TRIGGERS:
            if trigger in text:
                triggers_found.append(trigger)

        # Calculate risk based on triggers found
        if not triggers_found:
            base_risk = 0.0
        else:
            base_risk = min(0.3 + (len(triggers_found) * 0.2), 0.95)

        # Increase risk for multiple exclamation marks or all caps
        if "!!!" in text:
            base_risk = min(base_risk + 0.1, 1.0)

        # Check for all caps (excluding short words)
        words = text.split()
        caps_words = [w for w in words if len(w) > 3 and w.isupper()]
        if len(caps_words) > 2:
            base_risk = min(base_risk + 0.15, 1.0)

        return base_risk, triggers_found

    def _extract_key_phrases(self, text: str) -> List[str]:
        """Extract important phrases from text"""
        # Simple extraction based on common patterns
        key_phrases = []

        # Extract phrases with escalation triggers
        for trigger in self.ESCALATION_TRIGGERS:
            if trigger.lower() in text.lower():
                # Extract sentence containing trigger
                sentences = re.split(r'[.!?]+', text)
                for sentence in sentences:
                    if trigger.lower() in sentence.lower():
                        key_phrases.append(sentence.strip())
                        break

        # Limit to top 5 phrases
        return key_phrases[:5]

    def _calculate_confidence(self, text: str, emotion_confidence: float) -> float:
        """Calculate overall confidence in the analysis"""
        # Longer texts generally provide more confident analysis
        text_length = len(text.split())

        if text_length < 5:
            length_factor = 0.6
        elif text_length < 15:
            length_factor = 0.8
        else:
            length_factor = 1.0

        return min(emotion_confidence * length_factor, 0.98)

    def _detect_escalation_trend(self, results: List[SentimentResult]) -> str:
        """Detect if escalation is increasing, decreasing, or stable"""
        if len(results) < 2:
            return "stable"

        # Look at last 5 results
        recent = results[-5:]
        escalation_scores = [r.escalation_risk for r in recent]

        # Simple trend detection
        if len(escalation_scores) >= 3:
            first_half = sum(escalation_scores[:len(escalation_scores)//2])
            second_half = sum(escalation_scores[len(escalation_scores)//2:])

            if second_half > first_half + 0.2:
                return "increasing"
            elif second_half < first_half - 0.2:
                return "decreasing"

        return "stable"

    def _calculate_risk_level(self, avg_escalation: float, trend: str) -> str:
        """Calculate overall risk level"""
        if avg_escalation < 0.3:
            base_level = "low"
        elif avg_escalation < 0.6:
            base_level = "medium"
        else:
            base_level = "high"

        # Increase risk if trend is increasing
        if trend == "increasing" and base_level == "medium":
            return "high"

        return base_level


# Global sentiment analyzer instance
_sentiment_analyzer: Optional[SentimentAnalyzer] = None


def get_sentiment_analyzer() -> SentimentAnalyzer:
    """Get or create the global sentiment analyzer instance"""
    global _sentiment_analyzer
    if _sentiment_analyzer is None:
        _sentiment_analyzer = SentimentAnalyzer()
    return _sentiment_analyzer


# Convenience functions
async def analyze_sentiment(text: str) -> SentimentResult:
    """Analyze sentiment of a single text"""
    analyzer = get_sentiment_analyzer()
    return analyzer.analyze_text(text)


async def analyze_conversation_sentiment(messages: List[Dict[str, str]]) -> Dict:
    """Analyze sentiment across a conversation"""
    analyzer = get_sentiment_analyzer()
    return analyzer.analyze_conversation(messages)
