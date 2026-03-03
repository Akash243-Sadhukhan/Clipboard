# clipboard_manager/core/clipboard_monitor.py
import threading
import time
import json

# from ..Platform import  Clipboard
from Platform import Clipboard

class ClipboardMonitor(threading.Thread):
    def __init__(self, event_bus, interval=0.2):
        super().__init__(daemon=True)
        self.event_bus = event_bus
        self.interval = interval
        self._last = None

    def run(self):
        while True:
            try:
                current = Clipboard.get()
                if current and current != self._last:
                    self._last = current
                    # #region agent log
                    try:
                        with open(
                            "/Users/akash/Documents/Clipboard/.cursor/debug-bee660.log",
                            "a",
                        ) as f:
                            f.write(
                                json.dumps(
                                    {
                                        "sessionId": "bee660",
                                        "runId": "pre-fix",
                                        "hypothesisId": "H1",
                                        "location": "core/clipboard_monitor.py:run",
                                        "message": "new_clipboard_data_detected",
                                        "data": {
                                            "preview": str(current)[:80],
                                        },
                                        "timestamp": time.time(),
                                    }
                                )
                                + "\n"
                            )
                    except Exception:
                        pass
                    # #endregion
                    self.event_bus.emit("NEW_CLIPBOARD_DATA", current)
            except Exception as e:
                print(f"[ClipboardMonitor] Error: {e}")
            time.sleep(self.interval)
