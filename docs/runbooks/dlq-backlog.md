# DLQ Backlog

## Symptoms

- The dead-letter queue (DLQ) depth is growing and not draining.
- Messages have been sitting in the DLQ for hours or days.
- Operations dashboard shows a backlog count exceeding the normal threshold (> 100 messages).
- Recent incidents (provider outage, template error, bounce spike) generated a batch of failed messages that exhausted retries.

## Likely causes

- A resolved incident left behind a batch of messages that failed all retry attempts.
- The DLQ consumer is paused, crashed, or misconfigured.
- Messages in the DLQ have an error that will recur on replay (e.g., a template that is still broken, a provider that is still down) — replaying them without fixing the root cause will just re-fail them.
- A code deploy introduced a serialization bug causing messages to become unprocessable.

## How to confirm

Check which error codes are most common in recently failed deliveries (these are the messages that ended up in the DLQ):

```sql
SELECT error_code, provider, count(*) AS occurrences,
       min(occurred_at) AS first_seen,
       max(occurred_at) AS last_seen
FROM delivery_events
WHERE status = 'failed'
  AND occurred_at >= now() - interval '48 hours'
GROUP BY error_code, provider
ORDER BY occurrences DESC;
```

Cross-reference with active incidents:

```sql
SELECT title, severity, started_at, resolved_at
FROM incidents
WHERE resolved_at IS NULL
   OR resolved_at >= now() - interval '48 hours'
ORDER BY started_at DESC;
```

If the DLQ contains messages from a **resolved** incident (e.g., SMS outage that ended 6 hours ago) and the root cause is fixed, the messages are safe to replay. If the incident is **unresolved**, fix the root cause first.

## Fix steps

1. **Assess before replaying.** Check the DLQ message metadata (error code, tenant, template, channel) to understand why each batch failed.
2. **Confirm the root cause is resolved.** Cross-reference with the relevant runbook:
   - `PROVIDER_TIMEOUT` → [SMS Provider Timeout](./sms-provider-timeout.md) — is the provider back?
   - `TEMPLATE_RENDER_ERROR` → [Template Render Error](./template-render-error.md) — is the template fixed?
   - `HARD_BOUNCE` → [Hard-Bounce Spike](./hard-bounce-spike.md) — do NOT replay bounced messages; the addresses are invalid.
   - `RATE_LIMITED` → [429 Rate Limits](./429-rate-limits.md) — is the rate limit cleared?
3. **Filter before replaying.** Never replay the entire DLQ blindly:
   - Exclude messages with `HARD_BOUNCE` — they will bounce again.
   - Exclude messages older than 24 hours for time-sensitive templates (OTP, password reset) — they are no longer useful.
4. **Replay in small batches.** Process 100–500 messages at a time. Monitor the failure rate after each batch. If failures reappear, stop and investigate.
5. **Drain confirmed-dead messages.** Messages that cannot be replayed (expired OTPs, permanent bounces) should be archived out of the DLQ with a reason code.
6. **Verify the DLQ depth returns to zero** (or baseline) after the replay.

## Escalate when

- DLQ depth exceeds 5 000 messages.
- Messages have been in the DLQ for more than 48 hours without action.
- The DLQ consumer itself is failing (infrastructure issue, not message content).
- Replayed messages are re-failing at a rate above 10%.

See [Escalation Policy](../policies/escalation.md) — severity depends on the underlying cause and volume.

## Related

- [SMS Provider Timeout](./sms-provider-timeout.md)
- [Template Render Error](./template-render-error.md)
- [Hard-Bounce Spike](./hard-bounce-spike.md)
- [429 Rate Limits](./429-rate-limits.md)
- [Retry Policy](../policies/retries.md) — messages reach the DLQ after exhausting all retries.
- [Escalation Policy](../policies/escalation.md)
