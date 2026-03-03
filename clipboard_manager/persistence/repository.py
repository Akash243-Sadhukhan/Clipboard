import sqlite3
import hashlib
from pathlib import Path
import json
import time


DB_PATH = Path(__file__).resolve().parents[1] / "data" / "clipboard.db"


class HistoryRepository:
    """
    Lightweight repository around the SQLite history database.

    Optimizations:
    - Uses a single shared connection with WAL journaling for fast concurrent
      reads/writes from background threads.
    - De‑duplicates clips via a SHA‑256 hash so we do not store the same large
      string multiple times, which keeps both RAM usage (cache) and on‑disk
      size low.
    - Limits read size via the `limit` argument in `get_history`.
    """

    def __init__(self):
        DB_PATH.parent.mkdir(exist_ok=True)
        self.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL;")
        self._init()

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
                            "hypothesisId": "H4",
                            "location": "persistence/repository.py:__init__",
                            "message": "repository_initialized",
                            "data": {
                                "db_path": str(DB_PATH),
                            },
                            "timestamp": time.time(),
                        }
                    )
                    + "\n"
                )
        except Exception:
            pass
        # #endregion

    def _init(self):
        self.conn.execute(
            """
        CREATE TABLE IF NOT EXISTS clips(
            id INTEGER PRIMARY KEY,
            content TEXT NOT NULL,
            content_hash TEXT UNIQUE,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            use_count INTEGER DEFAULT 0
        )
        """
        )
        self.conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_created_at ON clips(created_at DESC)"
        )

    def _insert_clip(self, text: str) -> None:
        """
        Internal insert that de‑duplicates by content hash.
        """
        h = hashlib.sha256(text.encode("utf-8")).hexdigest()
        self.conn.execute(
            "INSERT OR IGNORE INTO clips(content,content_hash) VALUES (?,?)",
            (text, h),
        )
        self.conn.commit()

    # Public API used by HistoryManager
    def add_item(self, text: str) -> None:
        """
        Add a new clipboard entry to the history.

        Kept as a thin wrapper so HistoryManager does not know about hashing
        or SQL details.
        """
        if not text:
            return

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
                            "hypothesisId": "H4",
                            "location": "persistence/repository.py:add_item",
                            "message": "add_item_called",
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

        self._insert_clip(text)

    def get_history(self, limit: int = 50):
        """
        Return the most recent `limit` clips as sqlite Row objects.

        The small, bounded result set keeps RAM usage predictable even when
        the database grows large.
        """
        return self.conn.execute(
            "SELECT * FROM clips ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()

    def increment_use(self, clip_id: int) -> None:
        self.conn.execute(
            "UPDATE clips SET use_count = use_count + 1 WHERE id=?",
            (clip_id,),
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()