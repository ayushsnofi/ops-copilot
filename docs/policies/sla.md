# SLA Policy

## Delivery time targets

| Channel | Plan       | p95 delivery time | p99 delivery time |
| ------- | ---------- | ----------------- | ----------------- |
| Email   | Free       | 30 seconds        | 2 minutes         |
| Email   | Pro        | 10 seconds        | 30 seconds        |
| Email   | Enterprise | 5 seconds         | 15 seconds        |
| SMS     | Free       | 15 seconds        | 1 minute          |
| SMS     | Pro        | 5 seconds         | 15 seconds        |
| SMS     | Enterprise | 3 seconds         | 10 seconds        |
| Push    | Free       | 5 seconds         | 15 seconds        |
| Push    | Pro        | 2 seconds         | 5 seconds         |
| Push    | Enterprise | 1 second          | 3 seconds         |

## Uptime targets

| Plan       | Monthly uptime target | Allowed downtime/month |
| ---------- | --------------------- | ---------------------- |
| Free       | 99.0%                 | ~7 hours 18 minutes    |
| Pro        | 99.9%                 | ~43 minutes            |
| Enterprise | 99.95%                | ~22 minutes            |

## How uptime is measured

1. Uptime is calculated per calendar month as: `(total_minutes - downtime_minutes) / total_minutes * 100`.
2. A channel is considered "down" when its failure rate (excluding `HARD_BOUNCE`) exceeds 10% for 5 consecutive minutes.
3. Scheduled maintenance windows (announced 48 hours in advance) are excluded from downtime calculations.
4. Provider outages beyond our control count toward downtime — we do not exclude them.

## Delivery success rate targets

| Plan       | Target delivery rate (excluding hard bounces) |
| ---------- | --------------------------------------------- |
| Free       | 95%                                           |
| Pro        | 98%                                           |
| Enterprise | 99.5%                                         |

## Quota limits

| Plan       | Daily send limit         | Templates | Webhook endpoints |
| ---------- | ------------------------ | --------- | ----------------- |
| Free       | 1 000 notifications/day  | 5         | 1                 |
| Pro        | 50 000 notifications/day | 50        | 10                |
| Enterprise | 500 000 notifications/day| Unlimited | Unlimited         |

## SLA breach procedure

1. When a delivery time or uptime SLA is breached, an alert fires automatically based on the `provider_latency_p95_daily` and `failure_rate_by_tenant_channel` views.
2. The on-call engineer follows the [Escalation Policy](./escalation.md) to respond.
3. Enterprise tenants with a contractual SLA receive a formal incident report within 5 business days of a breach.
4. Credits for SLA breaches (enterprise plans only) are calculated per the terms in the tenant's contract.
