---
name: zalo-oa-zns-automator
description: Trigger when working with Zalo Official Account (OA) v3 messaging, Zalo Notification Service (ZNS) templates, Vietnam phone normalization (84xxxxxxxxx), ZNS VND quota/cost estimation, or Zalo webhook X-ZEvent-Signature SHA-256 verification.
---

# Zalo OA v3 & ZNS Automator

Use this skill to validate ZNS template batches, normalize Vietnam mobile numbers, estimate ZNS VND costs, build Zalo OA v3 message payloads, and verify Zalo webhook signatures with zero external dependencies.

## Workflow

1. **Validate ZNS Batches & Estimate VND Cost**
   - Run `python scripts/zns_validator.py templates/sample-zns-batch.json` (or target batch JSON).
   - Confirm all phone numbers normalize to `84xxxxxxxxx`, `template_data` values respect max character limits, and `mode: "development"` items are excluded from billable VND totals.

2. **Build OA v3 or ZNS Request Payloads**
   - Run `node scripts/oa_payload_builder.ts --type <cs|transaction|promotion|zns>` with `--user-id`, `--phone`, `--template-id`, `--order-code`, and `--mode`.
   - Use `references/zalo-oa-v3-endpoints.md` and `references/zns-template-rules.md` for endpoint URLs, attachment schemas, and parameter limits.

3. **Verify Zalo Webhook Signatures**
   - Run `node scripts/webhook_verifier.js --body '<json>' --signature 'mac=<hex>' --app-id <id> --timestamp <ts> --secret <secret>`.
   - Use `node scripts/webhook_verifier.js --self-test` to verify local SHA-256 constant-time validation.

4. **Safety & Privacy Rules**
   - Never commit real customer phone numbers, real OA IDs, or production `access_token` / `app_secret` values.
   - Always test new ZNS templates with `"mode": "development"` before switching to production.
