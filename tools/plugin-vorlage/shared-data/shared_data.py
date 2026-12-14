"""Share a plugin's values with the rest of the frame (DynaFrame Shared Data, Engine 2026.12.14+).

Other widgets (Overlay Studio: Content > Shared Data), automations, other plugins and,
if the owner ticks them under Plugins > Shared Data, Home Assistant via MQTT can then use them.

Usage:
    import shared_data
    SHARE = shared_data.Sharer(plugin, log)        # log(text, level) of the plugin
    SHARE.offer({"cpu": 12.5, "memory": 48.0})     # every tick; sends at most every `every` s,
                                                   # earlier when a value changed noticeably

The outputs themselves are declared in manifest.json under "SharedOutputs"
(ids ^[a-z][a-z0-9_-]{0,63}$, types number/integer/boolean/string/color/timestamp).
None marks a value as unavailable. Older DynaFrames without Shared Data: does nothing.
Do NOT add "shared-data-v2" to RequiredFeatures: the plugin should still install on older frames.
"""
import time
from datetime import datetime, timezone


class Sharer:
    def __init__(self, plugin, log=None, every=30, ttl=120, min_gap=5):
        self.plugin = plugin
        self.log = log or (lambda text, level="info": None)
        self.every, self.ttl, self.min_gap = every, ttl, min_gap
        self.last, self.at, self.ok = None, 0.0, None
        self.failures = 0

    def available(self):
        return callable(getattr(self.plugin, "publish_shared_data", None))

    @staticmethod
    def _changed(old, new):
        if old is None or set(old) != set(new):
            return True
        for key, value in new.items():
            before = old.get(key)
            if isinstance(value, float) and isinstance(before, (int, float)):
                if abs(value - before) >= max(1.0, abs(before) * 0.05):
                    return True
            elif value != before:
                return True
        return False

    def offer(self, values, force=False):
        """Send when due. Returns True/False for a send, None when nothing was sent."""
        if not self.available():
            return None
        t = time.time()
        due = force or t - self.at >= self.every
        if not due and (t - self.at < self.min_gap or not self._changed(self.last, values)):
            return None
        if self.failures >= 3 and t - self.at < 300:      # rejected a few times: try again every 5 min
            return None
        self.at = t
        try:
            ok = self.plugin.publish_shared_data(values, observed_at=datetime.now(timezone.utc),
                                                 ttl_seconds=self.ttl)
        except Exception as exc:  # noqa: BLE001  never let this disturb the widget
            ok = False
            if self.ok is not False:
                self.log(f"Shared data unavailable: {exc}", "warning")
        if ok is not False:
            ok = True
        if ok != self.ok:
            self.log("Values shared with other widgets and Home Assistant." if ok else
                     "DynaFrame did not accept the shared values (needs DynaFrame from 14 Dec 2026).",
                     "info" if ok else "warning")
        self.ok = ok
        self.failures = 0 if ok else self.failures + 1
        self.last = dict(values) if ok else None
        return ok

    def status(self):
        """For the plugin page: None = DynaFrame cannot share, True/False = last send."""
        return None if not self.available() else self.ok
