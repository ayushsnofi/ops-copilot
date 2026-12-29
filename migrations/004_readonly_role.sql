CREATE ROLE copilot_ro LOGIN PASSWORD 'ro';
GRANT CONNECT ON DATABASE ops TO copilot_ro;
GRANT USAGE ON SCHEMA public TO copilot_ro;
GRANT SELECT ON notification_final_status, failure_rate_by_tenant_channel,
 top_error_codes, provider_latency_p95_daily, daily_notification_volume TO copilot_ro;
ALTER ROLE copilot_ro SET statement_timeout = '5s'; 