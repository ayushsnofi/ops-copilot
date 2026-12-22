# Status API

## Endpoint

```
GET /api/v1/notifications/{notification_id}/status
```

## Description

Retrieve the current delivery status of a notification. Returns the most recent delivery event, including the provider, error code (if any), and latency.

## Path parameters

| Parameter         | Type | Description                                |
| ----------------- | ---- | ------------------------------------------ |
| `notification_id` | int  | The notification ID returned by the Send API. |

## Example request

```
GET /api/v1/notifications/100234/status
```

## Example response — delivered

```json
{
  "notification_id": 100234,
  "tenant_id": 3,
  "channel": "sms",
  "template": "otp",
  "status": "delivered",
  "provider": "twilio",
  "error_code": null,
  "latency_ms": 450,
  "created_at": "2026-12-15T10:30:00Z",
  "last_event_at": "2026-12-15T10:30:00.450Z"
}
```

## Example response — failed

```json
{
  "notification_id": 100235,
  "tenant_id": 3,
  "channel": "sms",
  "template": "otp",
  "status": "failed",
  "provider": "twilio",
  "error_code": "PROVIDER_TIMEOUT",
  "latency_ms": 15000,
  "created_at": "2026-12-15T10:31:00Z",
  "last_event_at": "2026-12-15T10:31:15Z"
}
```

## Status values

| Status      | Meaning                                                      |
| ----------- | ------------------------------------------------------------ |
| `sent`      | The notification has been accepted and dispatched to the provider. |
| `delivered` | The provider confirmed delivery to the end user.             |
| `failed`    | Delivery failed. Check `error_code` for the reason.          |
| `bounced`   | The message was rejected by the recipient's server (email only). |

## Error codes

See [Send API — Error codes](./send.md#error-codes) for the full list.

## Rate limits

This endpoint is read-only and does not count against the tenant's send quota. It is rate-limited to 100 requests/second per tenant to prevent polling abuse.
