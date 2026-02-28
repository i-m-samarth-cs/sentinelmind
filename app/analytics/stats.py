import time, collections

class StatsEngine:
    def __init__(self):
        self.hourly_events   = collections.defaultdict(int)
        self.zone_events     = collections.defaultdict(int)
        self.severity_count  = collections.defaultdict(int)
        self.total_incidents = 0
        self.prevented       = 0
        self._session_start  = time.time()

    def record(self, alert):
        h = time.strftime("%H")
        self.hourly_events[h]                           += 1
        self.zone_events[alert.get("zone", "?")]        += 1
        self.severity_count[alert.get("severity", "?")] += 1
        self.total_incidents += 1
        self.prevented       += 1

    def summary(self):
        up    = int(time.time() - self._session_start)
        h, r  = divmod(up, 3600)
        m, s  = divmod(r, 60)
        return {
            "total_incidents": self.total_incidents,
            "prevented":       self.prevented,
            "session_uptime":  f"{h:02d}:{m:02d}:{s:02d}",
            "hourly_events":   dict(self.hourly_events),
            "zone_events":     dict(self.zone_events),
            "severity_dist":   dict(self.severity_count),
            "critical_count":  self.severity_count.get("CRITICAL", 0),
            "high_count":      self.severity_count.get("HIGH", 0),
        }
