import math, random, collections, time

class FatigueNet:
    """
    Simulates a trained LSTM that ingests eye-aspect-ratio (EAR),
    head-pose angles, and blink frequency to output a fatigue score [0-1].
    Replace compute() with real model inference for production.
    """
    def __init__(self):
        self._history = collections.deque(maxlen=60)
        self._t0      = time.time()
        self._drift   = 0.0

    def _ear(self):
        t = time.time() - self._t0
        base = 0.30 - (self._drift * 0.12)
        return max(0.05, base + math.sin(t * 0.3) * 0.04 + random.gauss(0, 0.01))

    def _head_pitch(self):
        t = time.time() - self._t0
        return self._drift * 18 + math.sin(t * 0.15) * 5 + random.gauss(0, 1)

    def update_drift(self, d):
        self._drift = min(1.0, max(0.0, d))

    def compute(self, frame=None):
        ear   = self._ear()
        pitch = self._head_pitch()
        ear_score   = max(0, (0.22 - ear) / 0.22)
        pitch_score = min(1.0, max(0, (abs(pitch) - 8) / 20))
        self._history.append(ear_score * 0.6 + pitch_score * 0.4)
        score = sum(self._history) / len(self._history)
        return {
            "fatigue_score": round(min(1.0, score + self._drift * 0.3), 3),
            "ear":           round(ear, 3),
            "head_pitch":    round(pitch, 2),
            "eye_state":     "CLOSING" if ear < 0.20 else ("DROWSY" if ear < 0.25 else "OPEN"),
        }
