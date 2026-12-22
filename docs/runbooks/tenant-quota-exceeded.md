# Tenant Quota Exceeded

## Symptoms

- A specific tenant's sends start failing or queueing but other tenants are unaffected.
- The tenant (or their integration) reports that the API returns `429` or a quota-exceeded error.
- Internal metrics show the tenant's daily or monthly send volume has crossed their plan limit.

## Likely causes

- The tenant's notification volume has organically grown past their plan's allocation.
- A bug in the tenant's integration is sending duplicate notifications (retry loops, double-submits).
- The tenant launched a one-time campaign that consumed their entire quota.
- The tenant is on the free plan (lowest quota) and hitting the ceiling during normal operations.

## How to confirm

Check the tenant's recent send volume against plan limits:

```sql
SELECT t.name, t.plan,
       count(*) AS sends_last_24h
FROM notifications n
JOIN tenants t ON t.id = n.tenant_id
WHERE n.tenant_id = :tenant_id
  AND n.created_at >= now() - interval '24 hours'
GROUP BY t.name, t.plan;
```

Plan quotas:
- **Free**: 1 000 notifications/day
- **Pro**: 50 000 notifications/day
- **Enterprise**: 500 000 notifications/day (or custom)

Compare the `sends_last_24h` against the plan limit. Also check for duplicates:

```sql
SELECT user_id, template, channel, count(*) AS dupes
FROM notifications
WHERE tenant_id = :tenant_id
  AND created_at >= now() - interval '24 hours'
GROUP BY user_id, template, channel
HAVING count(*) > 3
ORDER BY dupes DESC
LIMIT 10;
```

If a user+template+channel combination appears many times, the tenant's integration may have a retry bug.

## Fix steps

1. Confirm the tenant's plan and current usage with the queries above.
2. If the tenant has a legitimate volume increase, discuss a plan upgrade (free → pro, pro → enterprise).
3. If duplicates are detected, notify the tenant about the likely integration bug and provide the duplicate data.
4. For immediate relief, temporarily raise the tenant's quota by 20% if they are pro or enterprise (not free), and document the override with an expiry date.
5. If the tenant is a free-plan user hitting the limit, the quota is working as designed — no override. Direct them to upgrade.
6. Remove any temporary quota overrides once the tenant has upgraded or fixed their integration.

## Escalate when

- An enterprise tenant is blocked and revenue impact is confirmed.
- Duplicate detection suggests a platform-side bug (not tenant integration).
- The tenant disputes the volume numbers (possible metering bug).

See [Escalation Policy](../policies/escalation.md) — **low severity** for free-plan users, **medium severity** for paying tenants.

## Related

- [429 Rate Limits](./429-rate-limits.md) — tenant quota is different from provider rate limits.
- [Send API](../api/send.md) — the API enforces tenant quotas.
- [SLA Policy](../policies/sla.md) — SLA targets by plan.
- [Escalation Policy](../policies/escalation.md)
