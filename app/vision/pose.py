import random, math, time

class PoseDetector:
    """
    MediaPipe Pose wrapper. Falls back to synthetic 33-landmark
    skeleton when mediapipe is not installed.
    """
    def __init__(self):
        self._real = False
        try:
            import mediapipe as mp
            self.mp_pose = mp.solutions.pose
            self.pose    = self.mp_pose.Pose()
            self._real   = True
        except Exception:
            pass
        self._t0 = time.time()

    def detect(self, frame=None):
        if self._real and frame is not None:
            import cv2
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            r   = self.pose.process(rgb)
            if r.pose_landmarks:
                return [{"x": lm.x, "y": lm.y, "z": lm.z, "visibility": lm.visibility}
                        for lm in r.pose_landmarks.landmark]
            return []
        t = time.time() - self._t0
        return [
            {"x": 0.5 + math.sin(t + i*0.3)*0.1 + random.gauss(0, 0.01),
             "y": 0.5 + math.cos(t + i*0.2)*0.15,
             "z": random.gauss(0, 0.05),
             "visibility": random.uniform(0.7, 1.0)}
            for i in range(33)
        ]
