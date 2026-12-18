# Zalo Official Account (OA) v3 API Endpoints

Reference for Zalo OA API v3 (`https://openapi.zalo.me/v3.0/oa/...`) and ZNS API v2 (`https://business.openapi.zalo.me/...`).

## Authentication Headers

- OA v3 endpoints require `access_token: <OA_ACCESS_TOKEN>` in HTTP headers.
- ZNS endpoints require `access_token: <OA_ACCESS_TOKEN>` and `Content-Type: application/json`.
- App-level verification uses `app_id` and `OA_APP_SECRET_PLACEHOLDER` for webhook HMAC-SHA256 verification.

## OA v3 Messaging Endpoints

| Category | Method | Endpoint | Notes |
| --- | --- | --- | --- |
| Customer Service (CS) | POST | `https://openapi.zalo.me/v3.0/oa/message/cs` | Interactive 48h window after user message |
| Transaction | POST | `https://openapi.zalo.me/v3.0/oa/message/transaction` | Order, billing, account updates |
| Promotion | POST | `https://openapi.zalo.me/v3.0/oa/message/promotion` | Requires user opt-in and quota |

### Standard OA v3 Payload Structure

```json
{
  "recipient": {
    "user_id": "1000000000000000011"
  },
  "message": {
    "text": "Order #DH-2026-0001 has been confirmed.",
    "attachment": {
      "type": "template",
      "payload": {
        "template_type": "transaction_order",
        "elements": [
          {
            "type": "header",
            "content": "Order Confirmation"
          },
          {
            "type": "text",
            "content": "Customer: Nguyen Van A"
          }
        ],
        "buttons": [
          {
            "title": "View Order",
            "type": "oa.open.url",
            "payload": {
              "url": "https://example.com/orders/DH-2026-0001"
            }
          }
        ]
      }
    }
  }
}
```

### Supported Attachment Types

1. `template`: Supports `transaction_order`, `transaction_billing`, `promotion`, `list`, `request_user_info`, `media`.
2. `file`: Document attachments (PDF, DOCX, XLSX) via `token` uploaded to `/v2.0/oa/upload/file`.
3. `image`: Image attachments via `attachment_id` or `url`.

## ZNS Endpoints

| Purpose | Method | Endpoint |
| --- | --- | --- |
| Send ZNS | POST | `https://business.openapi.zalo.me/message/template` |
| Get ZNS Template Info | GET | `https://business.openapi.zalo.me/template/info/v2?template_id=<ID>` |
| Get ZNS Quota | GET | `https://business.openapi.zalo.me/message/quota` |

## Webhook Verification (`X-ZEvent-Signature`)

Zalo signs webhook POST bodies using HMAC-SHA256 or SHA-256 concatenation depending on webhook version:

- **mac = `sha256(appId + data + timeStamp + OA_APP_SECRET_PLACEHOLDER)`**
- Header name: `X-ZEvent-Signature` formatted as `mac=<hex_digest>`
- Verify in constant time (`hmac.compare_digest` in Python, `crypto.timingSafeEqual` in Node.js).
- Also support standard HMAC-SHA256 (`sha256=<hex_digest>`) for local test harnesses.

### Common Webhook Events

- `user_send_text`, `user_send_image`, `user_send_link`
- `follow`, `unfollow`
- `user_received_message`, `user_seen_message`
- `oa_send_text`, `user_feedback`
