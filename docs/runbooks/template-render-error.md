# Template Render Error

## Symptoms

- A single tenant's notifications show near-100% failure rate for one specific template.
- `top_error_codes` shows `TEMPLATE_RENDER_ERROR` with occurrences concentrated on one tenant.
- Other tenants and other templates for the same tenant are unaffected.
- The affected template was recently created or updated by the tenant.

## Likely causes

- The template contains a syntax error (unclosed variable tag, missing closing bracket).
- The template references a variable that is not provided in the notification payload (e.g., `{{order.tracking_url}}` when no `order` object is passed).
- A template update introduced a breaking change — the previous version worked, the new one does not.
- The template engine received a payload with an unexpected data type (e.g., a list where a string was expected).

## How to confirm

Identify the tenant and template:

```sql
SELECT tenant_name, template,
       count(*) AS failures,
       round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY tenant_name), 2) AS failure_pct
FROM notification_final_status
WHERE final_status = 'failed'
  AND error_code = 'TEMPLATE_RENDER_ERROR'
  AND created_at >= now() - interval '7 days'
GROUP BY tenant_name, template
ORDER BY failures DESC
LIMIT 5;
```

Confirm the failure is isolated to that tenant + template combination:

```sql
SELECT final_status, count(*)
FROM notification_final_status
WHERE tenant_id = 7  -- replace with the affected tenant
  AND template = 'promo_v2'  -- replace with the affected template
GROUP BY final_status;
```

If the affected combination shows near-100% failure while other templates for the same tenant succeed, the template itself is the problem.

## Fix steps

1. Pull the template source from the template store for the affected tenant and template name.
2. Validate the template syntax using the template engine's lint/check mode (e.g., `jinja2` compile check or Handlebars precompile).
3. Identify the specific error — missing variable, syntax issue, or type mismatch.
4. If the tenant recently updated the template, diff it against the previous working version.
5. Roll back the template to the last known-good version to restore delivery immediately.
6. Notify the tenant of the syntax or variable error and provide the fix.
7. Once the tenant provides a corrected template, validate it in a staging environment before deploying to production.
8. Replay any queued messages from the DLQ once the template is fixed (see [DLQ Backlog](./dlq-backlog.md)).

## Escalate when

- The affected template handles OTP or transactional messages (users are locked out).
- Multiple templates for the same tenant are failing (may indicate a deeper integration issue).
- The template store itself is returning errors (not a content issue but an infrastructure issue).

See [Escalation Policy](../policies/escalation.md) — **medium severity** for a promo template, **high severity** if OTP or password-reset templates are affected.

## Related

- [DLQ Backlog](./dlq-backlog.md) — replay failed messages after fixing the template.
- [Templates API](../api/templates.md) — how templates are managed via the API.
- [Escalation Policy](../policies/escalation.md)
