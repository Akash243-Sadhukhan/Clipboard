-- clipboard_manager/persistence/schema.sql

CREATE TABLE IF NOT EXISTS clips (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT NOT NULL,
    content_hash TEXT NOT NULL UNIQUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_used_at DATETIME,
    use_count INTEGER DEFAULT 0,
    pinned INTEGER DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_clips_created_at
ON clips(created_at DESC);
