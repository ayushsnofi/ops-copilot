CREATE TABLE tenants(
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    plan TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE users(
    id SERIAL PRIMARY KEY,
    tenant_id INT REFERENCES tenants(id),
    email TEXT, 
    phone TEXT,
    push_token TEXT
);

CREATE TABLE notifications(
    id BIGSERIAL PRIMARY KEY,
    tenant_id INT REFERENCES tenants(id),
    user_id INT REFERENCES users(id),
    channel TEXT CHECK(channel IN "email","sms","push"),
    template TEXT,
    created_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE delivery_events (
    id BIGSERIAL PRIMARY KEY,
    notification_id BIGINT REFERENCES notifications(id),
    status TEXT CHECK(status IN "sent","delivered","failed","bounced"),
    provider TEXT,
    error_code TEXT,
    latency_ms INT,
    occured_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE incidents(
    id SERIAL PRIMARY KEY,
    tenant_id INT REFERENCES tenants(id), -- null = platform-wide
    title TEXT,
    description TEXT,
    severity TEXT,
    started_at TIMESTAMPTZ,
    resolved_at TIMESTAMPTZ
);

CREATE INDEX ON notifications(tenant_id,created_at);
CREATE INDEX ON delivery_events(notification_id);
CREATE INDEX ON delivery_events(status,occured_at);