# ZNS Template Validation & Pricing Rules

Reference rules for Zalo Notification Service (ZNS) template payloads, Vietnam phone normalization, and VND cost estimation.

## ZNS Request Schema (`POST /message/template`)

| Field | Type | Required | Rules |
| --- | --- | --- | --- |
| `phone` | string | Yes | Normalized to `84xxxxxxxxx` (11 digits total for mobile) |
| `template_id` | string | Yes | Numeric string, typically 5-10 digits (e.g. `"300001"`) |
| `template_data` | object | Yes | Key-value map matching approved template parameters |
| `tracking_id` | string | Recommended | Alphanumeric/dash/underscore, max 48 chars for idempotency |
| `mode` | string | Optional | `"development"` for sandbox testing without charging quota |

## Vietnam Phone Normalization Rules

Input formats accepted for normalization:
- `0900000001` -> `84900000001`
- `+84900000001` -> `84900000001`
- `84900000001` -> `84900000001`
- `090 000 0001` or `(+84) 90-000-0001` -> `84900000001`

Valid Vietnam mobile prefixes (after `84` or `0`):
- `3[2-9]` (Viettel)
- `5[25689]` (Vietnamobile / Gmobile)
- `7[06789]` (MobiFone)
- `8[1-9]` (Vinaphone / Itelecom / Wintel)
- `9[0-9]` (Viettel / MobiFone / Vinaphone / Vietnamobile)

Total normalized length must be 11 digits (`84` + 9 subscriber digits).

## `template_data` Parameter Limits

| Parameter Type | Max Length | Validation Notes |
| --- | --- | --- |
| `customer_name` / `name` | 50 chars | Non-empty string |
| `order_code` / `code` | 30 chars | ASCII alphanumeric, `-`, `_` |
| `otp` | 10 chars | Digits or short alphanumeric token |
| `status` | 50 chars | Order or delivery state |
| `date` / `time` | 30 chars | `DD/MM/YYYY` or ISO date |
| `amount` / `price` | 30 chars | Formatted currency string |
| `note` / `description` | 200 chars | General text parameter |
| Default string field | 200 chars | Safe ceiling for unspecified ZNS params |

## ZNS Quota & Cost Estimation (VND, Reference Baseline)

Actual ZNS pricing depends on template tier and monthly contract, so this toolkit uses transparent baseline reference rates in VND (excluding VAT):

| Message Type | Code | Reference Unit Cost (VND) | Notes |
| --- | --- | --- | --- |
| OTP / Authentication | `otp` | 220 | Highest delivery priority |
| Order / Transaction Update | `order_update` | 300 | Standard transactional ZNS |
| Service Rating | `rating` | 250 | Includes 1-5 star interactive widget |
| Post-purchase Care | `post_purchase` | 350 | Follow-up / warranty / care |

When `mode: "development"` is set, messages are flagged as sandbox (`billable: false`, estimated cost `0` VND).
