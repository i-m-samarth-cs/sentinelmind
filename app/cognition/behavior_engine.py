import random, time, collections, math
from app.ml.fatigue_model   import FatigueNet
from app.ml.anomaly_model   import AnomalyNet
from app.ml.sequence_model  import SequenceGuard
from app.ml.attention_model import AttentionTracker

HAZARD_CATALOG = [
    {"type":"DISTRACTION",    "icon":"!",  "color":"#f97316", "msg":"Operator attention diverted during active machinery"},
    {"type":"FATIGUE",        "icon":"Z",  "color":"#a855f7", "msg":"Micro-sleep pattern detected - fatigue score critical"},
    {"type":"MISSED_STEP",    "icon":"X",  "color":"#ef4444", "msg":"Procedure step skipped - safety protocol violated"},
    {"type":"UNSAFE_ZONE",    "icon":"!!", "color":"#ef4444", "msg":"Personnel entered restricted hazard zone"},
    {"type":"WRONG_SEQ",      "icon":">>", "color":"#f59e0b", "msg":"Incorrect operation sequence detected"},
    {"type":"PHONE_USE",      "icon":"P",  "color":"#f97316", "msg":"Mobile device usage during safety-critical task"},
    {"type":"HARNESS_FAIL",   "icon":"H",  "color":"#ef4444", "msg":"Harness not secured before height access"},
    {"type":"REACTION_DELAY", "icon":"T",  "color":"#a855f7", "msg":"Operator reaction time exceeds safe threshold"},
    {"type":"NO_PPE",         "icon":"E",  "color":"#ef4444", "msg":"Personal protective equipment not detected"},
    {"type":"CROWD_ANOMALY",  "icon":"C",  "color":"#0ea5e9", "msg":"Unusual personnel clustering in zone"},
    {"type":"SLIP_RISK",      "icon":"S",  "color":"#ffd60a", "msg":"Gait pattern indicates wet-floor slip risk"},
    {"type":"ERGONOMIC",      "icon":"B",  "color":"#10b981", "msg":"Awkward posture detected - musculoskeletal risk"},
]

class BehaviorEngine:
    def __init__(self):
        self.fatigue   = FatigueNet()
        self.anomaly   = AnomalyNet()
        self.sequence  = SequenceGuard()
        self.attention = AttentionTracker()
        self._history  = collections.deque(maxlen=120)
        self._t0       = time.time()
        self._drift    = 0.0

    def _drift_cycle(self):
        t            = time.time() - self._t0
        self._drift  = 0.5 + 0.45 * math.sin(t * 0.04) + random.gauss(0, 0.02)
        self._drift  = min(1.0, max(0.0, self._drift))
        self.fatigue.update_drift(self._drift)
        self.attention.update_drift(self._drift)

    def tick(self, detections=None, poses=None):
        self._drift_cycle()
        detections = detections or []
        poses      = poses      or []
        fat  = self.fatigue.compute()
        att  = self.attention.compute()
        anom = self.anomaly.update(detections, len(poses), fat["fatigue_score"])
        seq  = self.sequence.tick()
        risk = (
            fat["fatigue_score"]  * 0.30 +
            (1 - att["on_task"])  * 0.35 +
            anom                  * 0.25 +
            self._drift           * 0.10
        )
        risk = round(min(1.0, max(0.0, risk)) * 100, 1)
        snap = {
            "risk":      risk,
            "fatigue":   fat,
            "attention": att,
            "anomaly":   round(anom * 100, 1),
            "sequence":  self.sequence.status(),
            "seq_event": seq,
        }
        self._history.append(snap)
        return snap

    def pick_hazard(self, risk_score):
        p = risk_score / 100
        if random.random() > (0.08 + p * 0.22):
            return None
        h   = random.choice(HAZARD_CATALOG)
        sev = "CRITICAL" if risk_score > 80 else ("HIGH" if risk_score > 55 else ("MEDIUM" if risk_score > 30 else "LOW"))
        return {**h, "severity": sev, "risk_score": risk_score}

    def trend(self, n=20):
        return [s["risk"] for s in list(self._history)[-n:]]
