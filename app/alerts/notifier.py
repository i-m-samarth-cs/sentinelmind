import time, json, os
from datetime import datetime

os.makedirs("logs", exist_ok=True)

class Notifier:
    def __init__(self, socketio=None):
        self.socketio  = socketio
        self._cooldown = {}

    def fire(self, alert):
        t   = alert.get("type", "?")
        now = time.time()
        if now - self._cooldown.get(t, 0) < 4:
            return False
        self._cooldown[t] = now
        try:
            with open("logs/alerts.jsonl", "a") as f:
                f.write(json.dumps({**alert, "ts": datetime.now().isoformat()}) + "\n")
        except Exception:
            pass
        if self.socketio:
            self.socketio.emit("new_alert", alert)
        return True
