# Escalation Policy

## Severity levels

| Severity | Definition                                                                   | Examples                                                              |
| -------- | ---------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| Low      | A single tenant or non-critical channel is degraded. No revenue impact.      | Free-plan tenant hits quota, expired push tokens for one tenant.      |
| Medium   | A paying tenant is affected, or a non-critical feature is down for all.      | Template render error on a promo template, email bounce spike.        |
| High     | Transactional messages are failing, or a provider is fully down.             | SMS provider outage, SES account suspension, OTP delivery failures.   |
| Critical | All channels are down, or a data-loss event is in progress.                  | Database unreachable, DLQ overflow with message loss, full platform outage. |

## Who gets paged

| Severity | First responder         | Escalation (if no ack in SLA) | Executive notification     |
| -------- | ----------------------- | ----------------------------- | -------------------------- |
| Low      | On-call engineer        | —                             | —                          |
| Medium   | On-call engineer        | Engineering lead              | —                          |
| High     | On-call engineer        | Engineering lead + VP Eng     | CTO (informed, not paged)  |
| Critical | On-call engineer + lead | VP Eng + CTO                  | CEO (informed within 1 h)  |

## Response time SLAs

| Severity | Acknowledge      | First update     | Resolution target |
| -------- | ---------------- | ---------------- | ----------------- |
| Low      | 4 hours          | 8 hours          | 48 hours          |
| Medium   | 1 hour           | 2 hours          | 12 hours          |
| High     | 15 minutes       | 30 minutes       | 4 hours           |
| Critical | 5 minutes        | 15 minutes       | 1 hour            |

## Escalation procedure

1. The on-call engineer acknowledges the alert within the response time SLA.
2. If the on-call engineer does not acknowledge within the SLA, the alert auto-escalates to the next tier.
3. The first responder posts an initial assessment in the incident channel within the "first update" window.
4. All communication during an active incident happens in a dedicated incident channel, not DMs or email.
5. Post-incident: a blameless retrospective is held within 48 hours for high and critical incidents.

## Declaring an incident

1. Any engineer can declare an incident by creating a row in the `incidents` table with the appropriate severity.
2. The incident title should be specific: "Twilio SMS outage — PROVIDER_TIMEOUT" not "SMS is broken."
3. Set `started_at` to the time the issue was first observed, not when the incident was declared.
4. Set `resolved_at` only when the root cause is fixed AND the system has returned to normal operating metrics.
