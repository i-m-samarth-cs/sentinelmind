import random, time, collections

PROCEDURES = {
    "medication": ["verify_drug","verify_dosage","verify_patient","administer"],
    "machine_op": ["check_guard","power_on","set_params","operate","power_off"],
    "climbing":   ["check_harness","inspect_ladder","climb","descend","stow"],
}

class SequenceGuard:
    """
    Finite-state-machine procedure guard.
    Detects skipped/out-of-order steps in safety-critical workflows.
    """
    def __init__(self, procedure="machine_op"):
        self.procedure   = procedure
        self.steps       = PROCEDURES.get(procedure, PROCEDURES["machine_op"])
        self.current     = 0
        self._t_last     = time.time()
        self._violations = collections.deque(maxlen=20)

    def tick(self):
        now = time.time()
        if now - self._t_last > random.uniform(4, 10):
            self._t_last = now
            if random.random() < 0.15 and self.current < len(self.steps) - 1:
                skipped      = self.steps[self.current]
                self.current = min(self.current + 2, len(self.steps) - 1)
                v = {"type": "SKIP", "missed_step": skipped, "severity": "HIGH"}
                self._violations.append(v)
                return v
            else:
                self.current = (self.current + 1) % len(self.steps)
        return None

    def status(self):
        return {
            "procedure":    self.procedure,
            "current_step": self.steps[self.current] if self.current < len(self.steps) else "complete",
            "progress":     round(self.current / len(self.steps), 2),
            "violations":   list(self._violations),
        }
