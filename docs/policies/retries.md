# Retry Policy

## Which errors are retried

1. `PROVIDER_TIMEOUT` — the provider did not respond within the timeout window. Retried because the issue is typically transient.
2. `RATE_LIMITED` — the provider or tenant quota was exceeded. Retried with backoff to allow the rate limit window to reset.
3. Connection errors (TCP timeout, DNS resolution failure) — retried because network issues are often momentary.

## Which errors are NOT retried

1. `HARD_BOUNCE` — the recipient address is permanently invalid. Retrying will bounce again and damage sender reputation.
2. `INVALID_TOKEN` — the push token is expired or revoked. A new token must be registered by the client app.
3. `TEMPLATE_RENDER_ERROR` — the template itself is broken. Retrying with the same template and variables will produce the same error. Fix the template first.
4. Any `4xx` HTTP response from the provider (except `429`) — indicates a permanent client-side error (bad request, authentication failure).

## Retry schedule

| Attempt | Delay after previous attempt |
| ------- | ---------------------------- |
| 1       | immediate (first try)        |
| 2       | 1 minute                     |
| 3       | 5 minutes                    |
| 4       | 30 minutes                   |
| 5       | 2 hours                      |

## Backoff strategy

1. Delays use exponential backoff with jitter: the delay is the base value above ± 20% random jitter to avoid thundering herd.
2. Each attempt is logged as a `delivery_event` with its own status, error code, and latency.
3. After attempt 5 fails, the message is moved to the dead-letter queue (DLQ).
4. Messages in the DLQ are not automatically retried. See the [DLQ Backlog runbook](../runbooks/dlq-backlog.md) for the replay procedure.

## Per-channel notes

1. **Email (SES)**: SES handles its own internal retries for soft bounces. Our retry policy applies only to errors returned to us by SES (hard bounces, throttling).
2. **SMS (Twilio)**: Twilio does not retry on its side. All retries are ours.
3. **Push (FCM)**: FCM returns `INVALID_TOKEN` immediately for bad tokens. Timeout-based errors are retried by us.
