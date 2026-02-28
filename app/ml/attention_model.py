import math, random, time, collections

class AttentionTracker:
    """
    Gaze direction + head-pose attention scorer.
    Outputs attention score 0-100 (100 = fully focused).
    """
    def __init__(self):
        self._history = collections.deque(maxlen=40)
        self._t0      = time.time()
        self._drift   = 0.0

    def update_drift(self, d):
        self._drift = min(1.0, max(0.0, d))

    def compute(self):
        t          = time.time() - self._t0
        gaze_yaw   = self._drift * 0.6 + math.sin(t * 0.4) * 0.25 + random.gauss(0, 0.05)
        gaze_pitch = self._drift * 0.3 + math.sin(t * 0.2) * 0.1  + random.gauss(0, 0.03)
        on_task    = max(0.0, 1.0 - abs(gaze_yaw) * 1.5 - abs(gaze_pitch))
        score      = on_task * 100
        self._history.append(score)
        avg = sum(self._history) / len(self._history)
        return {
            "attention_score": round(avg, 1),
            "gaze_yaw":        round(gaze_yaw, 3),
            "gaze_pitch":      round(gaze_pitch, 3),
            "on_task":         round(on_task, 3),
            "state": "DISTRACTED" if avg < 35 else ("BORDERLINE" if avg < 60 else "FOCUSED"),
        }
