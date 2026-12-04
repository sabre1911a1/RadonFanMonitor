"""Optional best-effort Protect notifications. No network calls in alarm states."""
class Notifier:
    def __init__(self, cfg):
        self.cfg = cfg
        self.enabled = bool(cfg.get("unifi_enabled", False))
        self.previous = None
        self.incident = False
        self.queue = []
        self.next_try = 0
        self.last_result = "not sent"
        self.session = None

    def observe(self, state):
        if not self.enabled or state == self.previous:
            return
        self.previous = state
        event = None
        if state == "LOW_SUCTION_ALARM":
            event = "low_suction"
            self.incident = True
        elif state == "MONITOR_FAULT":
            event = "sensor_fault"
            self.incident = True
        elif state == "NORMAL" and self.incident:
            event = "recovery"
            self.incident = False
        if event and self.cfg.get("unifi_" + event + "_url"):
            if len(self.queue) >= 8:
                self.queue.pop(0)
                self.last_result = "queue overflow; oldest event dropped"
            self.queue.append(event)

    def poll(self, now, connected, pool):
        if not self.enabled or not connected or not self.queue or now < self.next_try:
            return
        self.next_try = now + 30
        event = self.queue[0]
        try:
            if self.session is None:
                import ssl
                import adafruit_requests
                context = ssl.create_default_context()
                ca = self.cfg.get("unifi_ca_file")
                if ca:
                    context.load_verify_locations(cafile=ca)
                self.session = adafruit_requests.Session(pool, context)
            with self.session.post(self.cfg["unifi_" + event + "_url"],
                                   headers={"X-API-Key": self.cfg["unifi_api_key"]},
                                   timeout=2, allow_redirects=False) as response:
                status = response.status_code
            self.last_result = event + ": HTTP " + str(status)
            if 200 <= status < 300:
                self.queue.pop(0)
                self.next_try = now + 2
            else:
                self.session = None
        except Exception:
            # Do not expose API key or URLs in diagnostics.
            self.last_result = event + ": delivery failed"
            self.session = None

    def disconnect(self):
        self.session = None
