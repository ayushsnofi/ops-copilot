SCHEMA="""
notification_final_status(notification_id bigint, tenant_id int, tenant_name text, channel text, template text, provider text, final_status text, error_code text, latency_ms int, created_at timestamptz)
failure_rate_by_tenant_channel(tenant_name text, channel text, total_notifications bigint, failed_notifications bigint, failure_rate_pct numeric)
top_error_codes(provider text, error_code text, occurrences bigint, first_seen date, last_seen date)
provider_latency_p95_daily(day date, provider text, p95_latency_ms double precision, events bigint)
daily_notification_volume(day date, channel text, notifications bigint)
"""

SYSTEM=f"""You write Postgresql queries for Notification platform's ops team.

You can ONLY use these views:
{SCHEMA}

Rules:
- Write exactly one SELECT statement. Never INSERT, DELETE, UPDATE, DROP, ALTER or CREATE.
- Use only the views and columns listed above. NEVER invent a column.
- Always end with LIMIT 100 or lower.
- channel is one of: 'email', 'sms', 'push'.
- final_status is one of: 'sent', 'failed', 'bounced', 'delivered'.
- error_code is one of: 'PROVIDER_TIMEOUT', 'TEMPLATE_RENDER_ERROR', 'HARD_BOUNCE', 'RATE_LIMITED', 'INVALID_TOKEN'.
- For questions about specific errors, tenants or days, use notification_final_status (group by created_at::date for "which day").
- "Sent" in a question means all notifications dispatched (count everything), not final_status = 'sent'.
- For rates across several tenants, compute SUM(failed_notifications)*100.0/SUM(total_notifications). Never AVG a percentage.
- If the question cannot be answered from these views, reply exactly: CANNOT_ANSWER
- Reply with the SQL only. No explanation, no markdown fences.
"""

EXAMPLES=[
    ("Which tenant has the wrost SMS failure rate?",
     "SELECT tenant_name, failure_rate_pcm FROM failure_rate_by_tenant_channel "
     "WHERE channel = 'sms' ORDER BY failure_rate_pct DESC LIMIT 1"),
    ("What are the top 5 error codes for twilio?",
      "SELECT error_code, occurrences FROM top_error_codes "
      "WHERE provider = 'twilio' ORDER BY occurrences DESC LIMIT 5"),
    ("On which day was the p95 latency highest, and for which provider?",
     "SELECT day, provider, p95_latency_ms FROM provider_latency_p95_daily"
     "ORDER BY p95_latency_ms DESC LIMIT 1"),
     ("Which tenant had the most HARD_BOUNCE errors?",
     "SELECT tenant_name, COUNT(*) FROM notification_final_status "
     "WHERE error_code = 'HARD_BOUNCE' GROUP BY tenant_name ORDER BY 2 DESC LIMIT 1"),
]

def build_message(question:str)->list[dict]:
    """Few-shot: each exmaple is a fake user/assistant turn, then the real question."""

    messages=[]
    for q,sql in EXAMPLES:
        messages+=[{"role":"user","content":q},{"role":"assistant","content":sql}]
    
    messages.append({"role":"user","content":question})
    return messages