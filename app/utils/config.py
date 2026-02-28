import os

class Config:
    CAMERA_ID          = int(os.getenv("CAMERA_ID", 0))
    RISK_THRESHOLD     = float(os.getenv("RISK_THRESHOLD", 0.65))
    FATIGUE_THRESHOLD  = float(os.getenv("FATIGUE_THRESHOLD", 0.70))
    ANOMALY_THRESHOLD  = float(os.getenv("ANOMALY_THRESHOLD", 0.60))
    ALERT_COOLDOWN     = int(os.getenv("ALERT_COOLDOWN", 5))
    MAX_ALERT_LOG      = int(os.getenv("MAX_ALERT_LOG", 200))
    MODEL_PATH         = os.getenv("MODEL_PATH", "models/yolov8n.pt")
    PORT               = int(os.getenv("PORT", 7860))
    HOST               = os.getenv("HOST", "0.0.0.0")
    ZONES = {
        "A": {"name": "Assembly Line",   "color": "#00e5ff"},
        "B": {"name": "Cutting Station", "color": "#ff2d55"},
        "C": {"name": "Packaging Area",  "color": "#00ff88"},
        "D": {"name": "Loading Dock",    "color": "#ffd60a"},
        "E": {"name": "Control Room",    "color": "#bf5af2"},
        "F": {"name": "Hazmat Section",  "color": "#ff6b00"},
    }

config = Config()
