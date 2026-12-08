-- Optional Neon PostgreSQL schema for a future hosted-history adapter.
-- The current starter stores run history locally in data/signal_history.json.
CREATE TABLE IF NOT EXISTS agent_runs (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    market TEXT NOT NULL,
    snapshot JSONB NOT NULL,
    signal JSONB NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_agent_runs_market_created_at
    ON agent_runs (market, created_at DESC);
