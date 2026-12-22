# ops-copilot

An AI-powered operations copilot for a multi-channel notification delivery platform. The system manages email (SES), SMS (Twilio), and push (FCM) notifications across tenants with free, pro, and enterprise plans.

## Project structure

```
migrations/        SQL schema and views
scripts/           Data generation and utilities
docs/
  runbooks/        8 operational runbooks (RAG corpus for week 2)
  api/             4 API reference docs
  policies/        3 policy docs (retries, escalation, SLA)
src/               Application code
```

## Docs token counts

Approximate token counts using `cl100k_base` encoding, for planning RAG chunk sizes.

| File                                | Tokens |
| ----------------------------------- | -----: |
| api/send.md                         |    612 |
| api/status.md                       |    511 |
| api/templates.md                    |    715 |
| api/webhooks.md                     |    697 |
| policies/escalation.md              |    613 |
| policies/retries.md                 |    500 |
| policies/sla.md                     |    614 |
| runbooks/429-rate-limits.md         |    746 |
| runbooks/dlq-backlog.md             |    891 |
| runbooks/expired-push-tokens.md     |    685 |
| runbooks/hard-bounce-spike.md       |    726 |
| runbooks/sms-provider-timeout.md    |    686 |
| runbooks/template-render-error.md   |    699 |
| runbooks/tenant-quota-exceeded.md   |    680 |
| runbooks/webhook-retries.md         |    770 |
| **TOTAL**                           | **10 145** |

Regenerate with: `uv run python scripts/count_tokens.py`
