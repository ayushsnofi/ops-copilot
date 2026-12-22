# Expired Push Tokens

## Symptoms

- Push channel failure rate rises steadily over days or weeks.
- `top_error_codes` shows `INVALID_TOKEN` increasing for the `fcm` provider.
- Users report not receiving push notifications despite having the app installed.
- No sudden spike — the growth is gradual as more tokens expire without being refreshed.

## Likely causes

- Users uninstalled the app but their `push_token` was never removed from the `users` table.
- App updates caused token rotation but the backend was not notified of the new token.
- FCM token TTL expired (tokens can go stale after extended inactivity, typically 2+ months).
- A client-side bug prevents the app from sending updated tokens to the backend on launch.

## How to confirm

Check the volume of `INVALID_TOKEN` errors over the past 7 days:

```sql
SELECT date_trunc('day', occurred_at)::date AS day,
       count(*) AS invalid_token_errors
FROM delivery_events
WHERE error_code = 'INVALID_TOKEN'
  AND provider = 'fcm'
  AND occurred_at >= now() - interval '7 days'
GROUP BY 1
ORDER BY 1;
```

Check what percentage of push sends are failing:

```sql
SELECT count(*) AS total_push,
       count(*) FILTER (WHERE final_status = 'failed' AND error_code = 'INVALID_TOKEN') AS invalid_token,
       round(100.0 * count(*) FILTER (WHERE final_status = 'failed' AND error_code = 'INVALID_TOKEN') / count(*), 2) AS pct
FROM notification_final_status
WHERE channel = 'push'
  AND created_at >= now() - interval '7 days';
```

If `INVALID_TOKEN` accounts for more than 5% of push sends, token hygiene is overdue.

## Fix steps

1. Run a token validation batch against the FCM Instance ID API to identify which tokens are no longer valid.
2. Mark invalid tokens as null in the `users` table:
   ```sql
   UPDATE users SET push_token = NULL
   WHERE push_token IN ( <list of invalid tokens from step 1> );
   ```
3. Notifications to users with a null `push_token` should fall back to the next available channel (email or SMS) or be skipped with a clear log entry.
4. Verify that the client app re-registers tokens on every launch and sends them to the backend. If not, file a bug with the mobile team.
5. Set up a weekly scheduled job to validate tokens in bulk and clean stale ones.
6. Monitor `INVALID_TOKEN` rate over the following 48 hours to confirm it is declining.

## Escalate when

- More than 20% of push sends are failing with `INVALID_TOKEN`.
- The client app has a confirmed bug preventing token refresh (requires a hotfix release).
- A specific tenant's entire push audience is unreachable.

See [Escalation Policy](../policies/escalation.md) — this is typically **low severity** unless it affects OTP delivery.

## Related

- [Retry Policy](../policies/retries.md) — `INVALID_TOKEN` is not retried (the token will not become valid).
- [Escalation Policy](../policies/escalation.md)
- [Send API](../api/send.md)
