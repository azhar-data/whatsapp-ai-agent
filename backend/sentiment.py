"""Lightweight bilingual sentiment and urgency heuristic (no model download required)."""
POSITIVE = {"thanks", "thank you", "great", "good", "awesome", "excellent", "zabardast", "shukriya", "khush", "well done"}
NEGATIVE = {"bad", "angry", "upset", "problem", "issue", "complaint", "disappointed", "urgent", "pareshan", "masla", "ghalat", "bura"}
URGENT = {"urgent", "emergency", "asap", "immediately", "foran", "jaldi", "abhi", "help", "madad"}


def analyze_sentiment(text: str) -> dict:
    value = (text or "").lower()
    positive = sum(1 for word in POSITIVE if word in value)
    negative = sum(1 for word in NEGATIVE if word in value)
    sentiment = "positive" if positive > negative else "negative" if negative > positive else "neutral"
    return {
        "sentiment": sentiment,
        "urgent": any(word in value for word in URGENT),
        "score": positive - negative,
    }
