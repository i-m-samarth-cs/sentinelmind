
# SentinelMind Vision Agent
<img width="1879" height="1030" alt="Screenshot 2026-02-28 202020" src="https://github.com/user-attachments/assets/7abc9eb8-42a9-453f-af0f-9ec3631fbec8" />

## Quick Start (Windows Git Bash)
```
cd ~/sentinelmind
pip install flask flask-socketio
python main.py
```
Then open: http://localhost:7860

<img width="1882" height="845" alt="Screenshot 2026-02-28 203848" src="https://github.com/user-attachments/assets/ef4342e5-03a2-4e3b-abfb-9a048932dd9e" />

## ML Modules
- FatigueNet      : EAR + head-pitch scoring
- AnomalyNet      : Isolation-Forest anomaly detection
- SequenceGuard   : FSM procedure step checker
- AttentionTracker: Gaze yaw/pitch attention scoring
- ObjectDetector  : YOLO v8 wrapper
- PoseDetector    : MediaPipe 33-landmark skeleton
- FaceAnalyzer    : 6-class emotion classifier
- BehaviorEngine  : Multi-signal risk fusion
![Uploading Screenshot 2026-02-28 203900.png…]()

=======
# sentinelmind
