# SMS Provider Timeout

## Symptoms

- Delivery failure rate for SMS channel spikes above 10%.
- `provider_latency_p95_daily` shows Twilio p95 latency exceeding 5 000 ms.
- Error code `PROVIDER_TIMEOUT` dominates `top_error_codes` for the `twilio` provider.
- Ops alerts fire on SMS SLA breach (delivery time > 3 s for pro/enterprise tenants).

## Likely causes

- Twilio is experiencing a regional or global outage.
- Network connectivity issue between our infrastructure and Twilio's API endpoint.
- Twilio rate-limit throttling due to a sudden volume spike (see [429 Rate Limits](./429-rate-limits.md)).

## How to confirm

Check the error code distribution for Twilio over the last 3 hours:

```sql
SELECT error_code, count(*) AS occurrences
FROM delivery_events
WHERE provider = 'twilio'
  AND occurred_at >= now() - interval '3 hours'
  AND error_code IS NOT NULL
GROUP BY error_code
ORDER BY occurrences DESC;
```

Check p95 latency trend for Twilio:

```sql
SELECT date_trunc('hour', occurred_at) AS hour,
       percentile_cont(0.95) WITHIN GROUP (ORDER BY latency_ms) AS p95_ms,
       count(*) AS events
FROM delivery_events
WHERE provider = 'twilio'
  AND occurred_at >= now() - interval '24 hours'
GROUP BY 1
ORDER BY 1;
```

Look for `PROVIDER_TIMEOUT` with latency above 5 000 ms. If p95 jumped from normal (~800 ms) to 5 000–30 000 ms and the error code is consistently `PROVIDER_TIMEOUT`, the provider is the bottleneck.

## Fix steps

1. Check Twilio's status page (status.twilio.com) for active incidents.
2. If Twilio confirms an outage, enable the SMS failover provider (if configured) by updating the provider routing config.
3. If no Twilio incident is posted, check our outbound network connectivity to `api.twilio.com` from each application pod.
4. If the issue is intermittent, increase the per-request timeout from 3 s to 8 s temporarily to let slow requests succeed.
5. If failures persist beyond 30 minutes with no Twilio resolution, pause non-critical SMS sends (marketing, promo templates) to reduce queue pressure and prioritize OTP and transactional messages.
6. Once Twilio recovery is confirmed, revert any timeout or routing changes.
7. Replay failed messages from the DLQ (see [DLQ Backlog](./dlq-backlog.md)).

## Escalate when

- The outage lasts longer than 1 hour with no Twilio status update.
- OTP or transactional SMS delivery rate drops below 90%.
- Multiple providers show timeout errors simultaneously.

See [Escalation Policy](../policies/escalation.md) — this is a **high severity** incident.

## Related

- [429 Rate Limits](./429-rate-limits.md)
- [DLQ Backlog](./dlq-backlog.md)
- [Retry Policy](../policies/retries.md)
- [Escalation Policy](../policies/escalation.md)
- [SLA Policy](../policies/sla.md)
