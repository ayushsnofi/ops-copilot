CREATE TABLE llm_calls (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    model TEXT,
    endpoint TEXT,
    output_tokens INT,
    input_tokens INT,
    latency TEXT,
    cost_usd NUMERIC(10,6),
    ok BOOLEAN NOT NULL,
    error TEXT
);

CREATE INDEX ON llm_calls(created_at);

