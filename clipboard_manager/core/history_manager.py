from queue import Queue, Empty
import threading
import json
import time


class HistoryManager:
    """
    Threaded clipboard history manager.

    Optimizations:
    - Uses a background worker and in‑memory cache so the UI never hits the
      database directly.
    - Batches consecutive writes from the queue to minimize commits and cache
      refreshes, which keeps the UI responsive under rapid copy bursts.
    - Keeps a bounded in‑memory history (`limit`) to cap RAM usage.
    """

    def __init__(self, event_bus, repository, limit: int = 50):
        self.bus = event_bus
        self.repo = repository
        self.limit = limit
        self._cache = []
        self._q: Queue[str] = Queue()

        # Automatically track clipboard changes emitted by ClipboardMonitor.
        self.bus.subscribe("NEW_CLIPBOARD_DATA", self._enqueue)

        threading.Thread(target=self._worker, daemon=True, name="history_worker").start()
        self._refresh()

    # Public API used by GUI
    def add_item(self, text: str) -> None:
        self._enqueue(text)

    def handle_save_event(self, text: str) -> None:
        """
        Explicit entry point for the GUI when the user triggers a
        "save current clipboard" hotkey.
        """
        # #region agent log
        try:
            with open(
                "/Users/akash/Documents/Clipboard/.cursor/debug-bee660.log", "a"
            ) as f:
                f.write(
                    json.dumps(
                        {
                            "sessionId": "bee660",
                            "runId": "pre-fix",
                            "hypothesisId": "H2",
                            "location": "core/history_manager.py:handle_save_event",
                            "message": "handle_save_event_called",
                            "data": {
                                "preview": str(text)[:80],
                            },
                            "timestamp": time.time(),
                        }
                    )
                    + "\n"
                )
        except Exception:
            pass
        # #endregion

        self._enqueue(text)

    def get_history(self):
        return self._cache

    def mark_used(self, clip_id: int) -> None:
        self.repo.increment_use(clip_id)
        self._refresh()

    # Internal
    def _enqueue(self, text: str) -> None:
        # Avoid enqueuing exact duplicates back‑to‑back to reduce DB writes.
        if text and (not self._cache or self._cache[0]["content"] != text):
            # #region agent log
            try:
                with open(
                    "/Users/akash/Documents/Clipboard/.cursor/debug-bee660.log", "a"
                ) as f:
                    f.write(
                        json.dumps(
                            {
                                "sessionId": "bee660",
                                "runId": "pre-fix",
                                "hypothesisId": "H2",
                                "location": "core/history_manager.py:_enqueue",
                                "message": "enqueue_clipboard_text",
                                "data": {
                                    "preview": str(text)[:80],
                                },
                                "timestamp": time.time(),
                            }
                        )
                        + "\n"
                    )
            except Exception:
                pass
            # #endregion

            self._q.put(text)

    def _worker(self) -> None:
        while True:
            # Block and wait for the first item
            text = self._q.get()
            self.repo.add_item(text)

            # #region agent log
            try:
                with open(
                    "/Users/akash/Documents/Clipboard/.cursor/debug-bee660.log", "a"
                ) as f:
                    f.write(
                        json.dumps(
                            {
                                "sessionId": "bee660",
                                "runId": "pre-fix",
                                "hypothesisId": "H3",
                                "location": "core/history_manager.py:_worker",
                                "message": "batch_start",
                                "data": {
                                    "first_preview": str(text)[:80],
                                },
                                "timestamp": time.time(),
                            }
                        )
                        + "\n"
                    )
            except Exception:
                pass
            # #endregion

            # Batch process: continue writing any other items that are already in the queue.
            # This prevents a storm of database reads (_refresh) if many items arrive at once.
            while not self._q.empty():
                try:
                    text = self._q.get_nowait()
                    self.repo.add_item(text)
                except Empty:
                    break  # Should not happen due to the `not self._q.empty()` check, but it's safe

            # After the batch is processed, refresh the cache and notify the UI once.
            self._refresh()
            self.bus.emit("HISTORY_UPDATED")

    def _refresh(self) -> None:
        self._cache = self.repo.get_history(self.limit)
