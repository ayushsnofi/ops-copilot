# Templates API

## Endpoint

```
POST   /api/v1/templates
GET    /api/v1/templates
GET    /api/v1/templates/{template_name}
PUT    /api/v1/templates/{template_name}
DELETE /api/v1/templates/{template_name}
```

## Description

Manage notification templates. Templates use variable interpolation (`{{variable_name}}`) and are validated on create and update. A template that fails validation is rejected before it can cause delivery errors.

## Request fields (create / update)

| Field      | Type   | Required | Description                                                   |
| ---------- | ------ | -------- | ------------------------------------------------------------- |
| `name`     | string | yes      | Template name in snake_case: `welcome`, `otp`, `order_update`, `promo_v2`, `password_reset`. |
| `channel`  | string | yes      | Channel this template is for: `email`, `sms`, or `push`.     |
| `subject`  | string | email    | Email subject line. Required for email templates.             |
| `body`     | string | yes      | Template body with `{{variable}}` placeholders.               |

## Example request — create

```json
POST /api/v1/templates
{
  "name": "order_update",
  "channel": "email",
  "subject": "Your order {{order_id}} has shipped",
  "body": "Hi {{user_name}}, your order {{order_id}} shipped on {{ship_date}}. Track it here: {{tracking_url}}"
}
```

## Example response

```json
{
  "name": "order_update",
  "channel": "email",
  "subject": "Your order {{order_id}} has shipped",
  "body": "Hi {{user_name}}, your order {{order_id}} shipped on {{ship_date}}. Track it here: {{tracking_url}}",
  "variables": ["order_id", "user_name", "ship_date", "tracking_url"],
  "created_at": "2026-12-15T09:00:00Z",
  "updated_at": "2026-12-15T09:00:00Z"
}
```

## Example request — get

```
GET /api/v1/templates/order_update
```

## Example response — get

```json
{
  "name": "order_update",
  "channel": "email",
  "subject": "Your order {{order_id}} has shipped",
  "body": "Hi {{user_name}}, your order ...",
  "variables": ["order_id", "user_name", "ship_date", "tracking_url"],
  "created_at": "2026-12-15T09:00:00Z",
  "updated_at": "2026-12-15T09:00:00Z"
}
```

## Error codes

| HTTP Status | Meaning                                                      |
| ----------- | ------------------------------------------------------------ |
| `201`       | Template created successfully.                               |
| `200`       | Template retrieved or updated successfully.                  |
| `400`       | Validation failed — syntax error in the template body, missing required field, or invalid channel. |
| `404`       | Template not found.                                          |
| `409`       | A template with this name already exists (use PUT to update). |
| `429`       | Rate limit exceeded.                                         |

## Rate limits

Template management endpoints are limited to 20 requests/minute per tenant.
