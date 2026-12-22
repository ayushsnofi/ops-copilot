# Webhooks API

## Endpoint

```
POST /api/v1/webhooks
GET  /api/v1/webhooks
PUT  /api/v1/webhooks/{webhook_id}
DELETE /api/v1/webhooks/{webhook_id}
```

## Description

Manage webhook endpoints for delivery status callbacks. When a notification transitions to `delivered`, `failed`, or `bounced`, an HTTP POST is sent to the registered webhook URL with the event payload.

## Create a webhook

### Request fields

| Field    | Type   | Required | Description                                                 |
| -------- | ------ | -------- | ----------------------------------------------------------- |
| `url`    | string | yes      | The HTTPS endpoint that will receive webhook events.        |
| `events` | array  | yes      | Event types to subscribe to: `delivered`, `failed`, `bounced`. |
| `secret` | string | no       | A shared secret used to sign payloads (HMAC-SHA256).        |

### Example request

```json
POST /api/v1/webhooks
{
  "url": "https://example.com/hooks/notifications",
  "events": ["delivered", "failed", "bounced"],
  "secret": "whsec_a1b2c3d4e5f6"
}
```

### Example response

```json
{
  "webhook_id": 17,
  "url": "https://example.com/hooks/notifications",
  "events": ["delivered", "failed", "bounced"],
  "created_at": "2026-12-15T10:00:00Z"
}
```

## Webhook event payload

When a delivery event occurs, the following JSON is POSTed to the registered URL:

```json
{
  "event": "failed",
  "notification_id": 100235,
  "tenant_id": 3,
  "channel": "sms",
  "template": "otp",
  "status": "failed",
  "provider": "twilio",
  "error_code": "PROVIDER_TIMEOUT",
  "latency_ms": 15000,
  "occurred_at": "2026-12-15T10:31:15Z"
}
```

## Retry schedule

If the webhook endpoint returns a non-2xx response or times out (10 s), the event is retried:

| Attempt | Delay       |
| ------- | ----------- |
| 1       | immediate   |
| 2       | 1 minute    |
| 3       | 5 minutes   |
| 4       | 30 minutes  |
| 5       | 2 hours     |

After 5 failed attempts, the event is moved to the DLQ. See [Webhook Retries runbook](../runbooks/webhook-retries.md).

## Error codes

| HTTP Status | Meaning                                           |
| ----------- | ------------------------------------------------- |
| `201`       | Webhook created successfully.                     |
| `400`       | Invalid request (missing URL, invalid event type). |
| `404`       | Webhook not found (for PUT/DELETE).               |
| `409`       | A webhook with this URL already exists.           |
| `429`       | Rate limit exceeded.                              |

## Rate limits

Webhook management endpoints are limited to 10 requests/minute per tenant.
