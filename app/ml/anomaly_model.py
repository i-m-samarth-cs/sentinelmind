import random, collections

class AnomalyNet:
    """
    Isolation-Forest-inspired anomaly scorer.
    Detects deviations from learned normal behaviour sequences.
    Replace update() with sklearn IsolationForest for production.
    """
    def __init__(self, window=30):
        self.window   = window
        self._buf     = collections.deque(maxlen=window)
        self._baseline = None

    def _feature_vector(self, detections, pose_count, fatigue):
        n_det      = len(detections)
        unsafe_cls = sum(1 for d in detections if d.get("class") in (0, 2, 5))
        return [n_det, unsafe_cls, pose_count, fatigue]

    def _isolation_score(self, vec):
        if self._baseline is None:
            return 0.0
        dist = sum((a - b) ** 2 for a, b in zip(vec, self._baseline)) ** 0.5
        return min(1.0, dist / (len(vec) * 2))

    def update(self, detections, pose_count, fatigue_score):
        fv = self._feature_vector(detections, pose_count, fatigue_score)
        self._buf.append(fv)
        if len(self._buf) >= self.window // 2:
            n = len(self._buf)
            self._baseline = [sum(x[i] for x in self._buf) / n for i in range(len(fv))]
        raw = self._isolation_score(fv)
        return round(min(1.0, max(0.0, raw + random.gauss(0, 0.03))), 3)
