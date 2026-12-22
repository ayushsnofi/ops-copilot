-- Helper: one row per notification, with its LAST delivery event
CREATE VIEW notification_final_status AS
SELECT DISTINCT ON (n.id)
  n.id          AS notification_id,
  n.tenant_id,
  t.name        AS tenant_name,
  n.channel,
  n.template,
  n.created_at,
  e.status      AS final_status,
  e.provider,
  e.error_code,
  e.latency_ms
FROM notifications n
JOIN tenants t          ON t.id = n.tenant_id
JOIN delivery_events e  ON e.notification_id = n.id
ORDER BY n.id, e.occurred_at DESC;

-- 1. Failure rate by tenant and channel
CREATE VIEW failure_rate_by_tenant_channel AS
SELECT
  tenant_id,
  tenant_name,
  channel,
  count(*) AS total_notifications,
  count(*) FILTER (WHERE final_status IN ('failed','bounced')) AS failed_notifications,
  round(100.0 * count(*) FILTER (WHERE final_status IN ('failed','bounced')) / count(*), 2) AS failure_rate_pct
FROM notification_final_status
GROUP BY tenant_id, tenant_name, channel;

-- 2. Top error codes
CREATE VIEW top_error_codes AS
SELECT
  error_code,
  provider,
  count(*)         AS occurrences,
  min(occurred_at) AS first_seen,
  max(occurred_at) AS last_seen
FROM delivery_events
WHERE error_code IS NOT NULL
GROUP BY error_code, provider
ORDER BY occurrences DESC;

-- 3. p95 provider latency per day
CREATE VIEW provider_latency_p95_daily AS
SELECT
  date_trunc('day', occurred_at)::date AS day,
  provider,
  percentile_cont(0.95) WITHIN GROUP (ORDER BY latency_ms) AS p95_latency_ms,
  count(*) AS events
FROM delivery_events
WHERE latency_ms IS NOT NULL
GROUP BY 1, 2;

-- 4. Daily volume per channel
CREATE VIEW daily_notification_volume AS
SELECT
  date_trunc('day', created_at)::date AS day,
  channel,
  count(*) AS notifications
FROM notifications
GROUP BY 1, 2;