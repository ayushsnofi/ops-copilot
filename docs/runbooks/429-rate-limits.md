# 429 Rate Limits

## Symptoms

- `top_error_codes` shows `RATE_LIMITED` errors increasing across one or more providers.
- Delivery latency spikes as the system backs off and retries.
- Burst sends (marketing campaigns, batch OTPs) trigger the spike, then it subsides.
- Provider dashboards or logs show HTTP 429 responses.

## Likely causes

- A tenant launched a large campaign that exceeded the provider's per-second or per-minute rate limit.
- Multiple tenants are sending simultaneously, and the aggregate volume exceeds the provider's account-level quota.
- The retry mechanism is amplifying load — retries of rate-limited messages are themselves being rate-limited, creating a feedback loop.
- Provider reduced the rate limit on our account without prior notice (capacity change, abuse flag).

## How to confirm

Check the volume of `RATE_LIMITED` errors by provider over the last 6 hours:

```sql
SELECT provider,
       date_trunc('hour', occurred_at) AS hour,
       count(*) AS rate_limited
FROM delivery_events
WHERE error_code = 'RATE_LIMITED'
  AND occurred_at >= now() - interval '6 hours'
GROUP BY provider, 1
ORDER BY 1, provider;
```

Identify which tenant(s) are driving the volume:

```sql
SELECT n.tenant_id, t.name AS tenant_name, count(*) AS rate_limited
FROM delivery_events e
JOIN notifications n ON n.id = e.notification_id
JOIN tenants t ON t.id = n.tenant_id
WHERE e.error_code = 'RATE_LIMITED'
  AND e.occurred_at >= now() - interval '6 hours'
GROUP BY n.tenant_id, t.name
ORDER BY rate_limited DESC
LIMIT 5;
```

If one tenant accounts for the majority of 429s, the issue is tenant-driven. If it is spread evenly, the account quota is the bottleneck.

## Fix steps

1. Identify the tenant and channel driving the 429s using the queries above.
2. If a single tenant is responsible, throttle that tenant's send rate to their plan limit (see [Tenant Quota Exceeded](./tenant-quota-exceeded.md)).
3. Enable exponential backoff on retries if not already active — start at 1 s, cap at 60 s, with jitter.
4. If the aggregate volume exceeds the provider's account quota, request a quota increase from the provider (SES: Service Quotas console; Twilio: support ticket; FCM: typically not rate-limited per-account).
5. For immediate relief, spread the sends over a longer window by adding a per-tenant send rate limiter in the queue consumer.
6. Once 429 errors drop to normal background levels (< 0.5% of sends), remove any temporary rate overrides.

## Escalate when

- 429 errors persist for more than 2 hours despite backoff and throttling.
- The provider has flagged or suspended the account.
- OTP or transactional messages are being rate-limited (user-facing impact).

See [Escalation Policy](../policies/escalation.md) — **medium severity** for marketing sends, **high severity** if transactional messages are affected.

## Related

- [Tenant Quota Exceeded](./tenant-quota-exceeded.md)
- [SMS Provider Timeout](./sms-provider-timeout.md) — rate limits can cause timeout-like behavior.
- [Retry Policy](../policies/retries.md)
- [Escalation Policy](../policies/escalation.md)
- [SLA Policy](../policies/sla.md)
