# zalo-oa-zns-automator

Zero-dependency toolkit for Zalo Official Account (OA) v3 messaging and Zalo Notification Service (ZNS) template automation.

## Capabilities

1. **ZNS Template & Batch Validation (`scripts/zns_validator.py`)**
   - Normalizes Vietnam mobile numbers (`090...`, `+8490...`, `8490...`) to `84xxxxxxxxx`.
   - Validates `template_id`, `template_data` parameter character limits, `tracking_id`, and `mode: "development"`.
   - Estimates ZNS quota and VND cost per message type (`otp`, `order_update`, `rating`, `post_purchase`).
   - Validates Zalo OA v3 CS, Transaction, and Promotion message payloads.

2. **OA v3 & ZNS Payload Builder (`scripts/oa_payload_builder.ts`)**
   - Native Node.js 26 TypeScript CLI (type-stripping compatible, zero dependencies).
   - Generates ready-to-send OA v3 (`cs`, `transaction`, `promotion`) and ZNS (`/message/template`) JSON requests.

3. **Webhook Signature Verification (`scripts/webhook_verifier.js`)**
   - Constant-time verification of `X-ZEvent-Signature` (`mac=` SHA-256 and `sha256=` HMAC).
   - Classifies Zalo OA webhook events (`user_send_text`, `follow`, `unfollow`, `user_received_message`, `user_feedback`).

## Quickstart

Validate the synthetic ZNS batch and estimate VND cost:

```bash
python scripts/zns_validator.py templates/sample-zns-batch.json
```

Build an OA v3 transaction payload:

```bash
node scripts/oa_payload_builder.ts --type transaction --order-code DH-2026-0001
```

Run the webhook signature verifier self-test:

```bash
node scripts/webhook_verifier.js --self-test
```

Run all checks via Bash or PowerShell:

```bash
bash scripts/run_zalo_zns.sh templates/sample-zns-batch.json
```

```powershell
.\scripts\Invoke-ZaloZns.ps1 -BatchFile .\templates\sample-zns-batch.json
```

## Repository Layout

- `plugin.json`: Plugin manifest for `zalo-oa-zns-automator`.
- `SKILL.md` and `skills/zalo-oa-zns-automator/SKILL.md`: Agent skill instructions.
- `references/`: Zalo OA v3 endpoint and ZNS template validation references.
- `templates/`: Synthetic ZNS batch JSON and HTML campaign quota plan.
- `scripts/`: Pure Python 3.12, Node.js 26 TypeScript/JavaScript, Bash, and PowerShell utilities.
