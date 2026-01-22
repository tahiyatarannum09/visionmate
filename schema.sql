-- Drop tables if they exist to ensure clean slate during dev (Optional, or just CREATE IF NOT EXISTS)
-- we will use CREATE IF NOT EXISTS for safety

CREATE TABLE IF NOT EXISTS devices (
    device_id TEXT PRIMARY KEY,
    device_name TEXT,
    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sessions (
    session_id TEXT PRIMARY KEY,
    source_device TEXT,
    target_device TEXT,
    status TEXT DEFAULT 'Pending', -- Pending / Paired / Completed
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS transfers (
    transfer_id TEXT PRIMARY KEY,
    session_id TEXT REFERENCES sessions(session_id),
    file_name TEXT,
    file_size BIGINT,
    status TEXT DEFAULT 'Pending', -- Pending / In-progress / Completed
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
