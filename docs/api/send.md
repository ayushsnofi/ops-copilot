# Send API

## Endpoint

```
POST /api/v1/notifications
```

## Description

Send a notification to a user via email, SMS, or push. The notification is queued for delivery and processed asynchronously. A `notification_id` is returned immediately for tracking.

## Request fields

| Field       | Type   | Required | Description                                                        |
| ----------- | ------ | -------- | ------------------------------------------------------------------ |
| `tenant_id` | int    | yes      | The tenant sending the notification.                               |
| `user_id`   | int    | yes      | The recipient user. Must belong to the tenant.                     |
| `channel`   | string | yes      | Delivery channel: `email`, `sms`, or `push`.                      |
| `template`  | string | yes      | Template name: `welcome`, `otp`, `order_update`, `promo_v2`, `password_reset`. |
| `variables` | object | no       | Key-value pairs to interpolate into the template.                  |

## Example request

```json
{
  "tenant_id": 3,
  "user_id": 42,
  "channel": "sms",
  "template": "otp",
  "variables": {
    "code": "839201",
    "expires_in": "5 minutes"
  }
}
```

## Example response

```json
{
  "notification_id": 100234,
  "status": "sent",
  "created_at": "2026-12-15T10:30:00Z"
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

| Code                     | Channel    | Meaning                                      |
| ------------------------ | ---------- | -------------------------------------------- |
| `PROVIDER_TIMEOUT`       | sms        | The SMS provider did not respond in time.     |
| `TEMPLATE_RENDER_ERROR`  | all        | The template failed to render with the given variables. |
| `HARD_BOUNCE`            | email      | The recipient address is permanently invalid. |
| `RATE_LIMITED`            | all        | Provider or tenant rate limit exceeded.       |
| `INVALID_TOKEN`          | push       | The push token is expired or invalid.         |

## Rate limits

| Plan       | Limit                        |
| ---------- | ---------------------------- |
| Free       | 1 000 notifications/day      |
| Pro        | 50 000 notifications/day     |
| Enterprise | 500 000 notifications/day    |

Exceeding the limit returns HTTP `429` with a `Retry-After` header.
