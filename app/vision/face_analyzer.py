import random

EMOTIONS = ["neutral", "focused", "stressed", "tired", "alert", "confused"]

class FaceAnalyzer:
    """
    Emotion classifier. Replace analyze() with DeepFace or
    a fine-tuned ResNet for production face analysis.
    """
    def analyze(self, frame=None):
        probs = [random.random() for _ in EMOTIONS]
        total = sum(probs)
        probs = [p / total for p in probs]
        top   = EMOTIONS[probs.index(max(probs))]
        return {
            "dominant_emotion": top,
            "emotion_scores":   {e: round(p, 3) for e, p in zip(EMOTIONS, probs)},
            "face_detected":    random.random() > 0.1,
        }
