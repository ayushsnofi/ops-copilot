# Webhook Retries

## Symptoms

- Webhook delivery logs show repeated `5xx` or timeout errors for a specific customer endpoint.
- The webhook retry queue depth is growing.
- The customer reports they are not receiving webhook events (delivery status callbacks, bounce notifications).
- After the retry schedule is exhausted, events land in the DLQ (see [DLQ Backlog](./dlq-backlog.md)).

## Likely causes

- The customer's webhook endpoint is down or unreachable (server outage, DNS issue, expired TLS certificate).
- The endpoint is overloaded and responding slowly, causing our requests to time out (10 s default).
- The customer changed their endpoint URL or authentication scheme without updating their webhook configuration.
- A firewall or WAF rule on the customer's side is blocking requests from our IP range.

## How to confirm

There is no `delivery_events` row for webhook delivery itself — webhooks are outbound HTTP calls to customer endpoints, tracked in the webhook delivery log. Check the application logs for the customer's tenant:

```sql
-- Check if the tenant's notifications are being delivered but webhooks are failing
SELECT final_status, count(*)
FROM notification_final_status
WHERE tenant_id = :tenant_id
  AND created_at >= now() - interval '24 hours'
GROUP BY final_status;
```

If notifications are being delivered successfully but the customer says they are not seeing events, the webhook layer is the problem, not the notification pipeline.

Check the webhook retry queue depth in the application monitoring dashboard. Look for:
- HTTP status codes: `502`, `503`, `504`, or connection timeout.
- Target endpoint URL and whether it resolves.

## Fix steps

1. Verify the customer's webhook endpoint is reachable: `curl -sS -o /dev/null -w '%{http_code}' <endpoint_url>`.
2. If the endpoint is unreachable, notify the customer with the specific error (DNS failure, TLS error, 5xx response).
3. If the endpoint is reachable but returning errors, check whether our request format matches what they expect (Content-Type, auth header, payload schema).
4. While the customer fixes their endpoint, webhooks will continue retrying per the [Retry Policy](../policies/retries.md):
   - Attempt 1: immediate
   - Attempt 2: 1 minute
   - Attempt 3: 5 minutes
   - Attempt 4: 30 minutes
   - Attempt 5: 2 hours
   - After 5 failures: moved to DLQ
5. Once the customer confirms their endpoint is restored, replay events from the DLQ (see [DLQ Backlog](./dlq-backlog.md)).
6. If the customer needs to change their endpoint URL, guide them through the Webhooks API (see [Webhooks API](../api/webhooks.md)).

## Escalate when

- An enterprise customer's webhook endpoint has been down for more than 4 hours and they are unresponsive.
- The webhook retry queue depth exceeds 10 000 events (risk of DLQ overflow).
- Multiple customers' endpoints are failing simultaneously (possible outbound network issue on our side).

See [Escalation Policy](../policies/escalation.md) — **low severity** for a single customer, **medium severity** if it affects multiple customers or if the customer is enterprise.

## Related

- [DLQ Backlog](./dlq-backlog.md) — where events go after retries are exhausted.
- [Webhooks API](../api/webhooks.md) — how customers configure their endpoints.
- [Retry Policy](../policies/retries.md) — the retry schedule.
- [Escalation Policy](../policies/escalation.md)
