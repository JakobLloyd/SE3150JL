from pathlib import Path


class ExternalMonitor:
    def __init__(self, log_path="battery_events.log"):
        self.log_path = Path(log_path)

    def notify_drain(self, charge):
        self._record("drain", charge)

    def notify_recharge(self, charge):
        self._record("recharge", charge)

    def _record(self, event, charge):
        with self.log_path.open("a", encoding="utf-8") as log:
            log.write(f"{event}: {charge}\n")
