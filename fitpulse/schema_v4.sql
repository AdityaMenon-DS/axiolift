-- FitPulse release 5 (additive): daily counter for AI photo estimates
CREATE TABLE IF NOT EXISTS ai_usage (
    user_id   INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    day       TEXT NOT NULL,
    n         INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, day)
);
