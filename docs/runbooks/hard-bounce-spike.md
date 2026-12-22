# Hard-Bounce Spike

## Symptoms

- `failure_rate_by_tenant_channel` shows the email channel failure rate jumping above 5%.
- `top_error_codes` shows `HARD_BOUNCE` as the leading error code for the `ses` provider.
- Bounce rate climbs rapidly over a few hours rather than gradually — 20–40% of email sends bouncing.
- SES reputation dashboard may show a complaint or bounce rate warning.

## Likely causes

- A marketing or promo blast was sent to a stale list containing invalid or deactivated addresses.
- A partner or tenant imported a purchased/unverified email list.
- An email service provider (ISP) is rejecting mail from a specific sending domain due to reputation degradation.
- DNS misconfiguration (SPF/DKIM/DMARC) causing receiving servers to reject mail.

## How to confirm

Check bounce volume over the last 24 hours by tenant:

```sql
SELECT tenant_name, count(*) AS bounces
FROM notification_final_status
WHERE final_status = 'bounced'
  AND error_code = 'HARD_BOUNCE'
  AND created_at >= now() - interval '24 hours'
GROUP BY tenant_name
ORDER BY bounces DESC
LIMIT 10;
```

Compare bounce rate against normal baseline:

```sql
SELECT channel,
       count(*) AS total,
       count(*) FILTER (WHERE final_status = 'bounced') AS bounced,
       round(100.0 * count(*) FILTER (WHERE final_status = 'bounced') / count(*), 2) AS bounce_pct
FROM notification_final_status
WHERE channel = 'email'
  AND created_at >= now() - interval '24 hours'
GROUP BY channel;
```

A normal bounce rate is under 2%. If it exceeds 5%, the spike is confirmed. Check which tenant and template are responsible.

## Fix steps

1. Identify the tenant(s) driving the spike using the first query above.
2. Pause email sends for the affected tenant(s) to stop further reputation damage.
3. Extract the bounced addresses:
   ```sql
   SELECT DISTINCT u.email
   FROM notification_final_status nfs
   JOIN users u ON u.id = (SELECT user_id FROM notifications WHERE id = nfs.notification_id)
   WHERE nfs.final_status = 'bounced'
     AND nfs.error_code = 'HARD_BOUNCE'
     AND nfs.created_at >= now() - interval '24 hours';
   ```
4. Add bounced addresses to the suppression list so they are excluded from future sends.
5. Check the SES account reputation dashboard for bounce rate warnings. If the account is under review, file a support case with AWS.
6. Notify the tenant that their list needs cleaning. Require re-verification of their email list before re-enabling sends.
7. Resume email sends once the bounce rate returns below 2%.

## Escalate when

- SES account is placed in probation or sending is suspended by AWS.
- Bounce rate exceeds 10% across all tenants (not isolated to one).
- Legitimate transactional email (OTP, password reset) is bouncing.

See [Escalation Policy](../policies/escalation.md) — this is a **medium severity** incident unless SES suspension makes it **high**.

## Related

- [Retry Policy](../policies/retries.md) — hard bounces are never retried.
- [Escalation Policy](../policies/escalation.md)
- [SLA Policy](../policies/sla.md)
- [Send API](../api/send.md)
