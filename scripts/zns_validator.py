#!/usr/bin/env python3
"""Zalo OA v3 & ZNS Validator, Phone Normalizer, Cost Estimator, and Webhook Verifier.

Zero external dependencies (pure Python 3.12 stdlib).
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import re
import sys
from pathlib import Path
from typing import Any

VN_MOBILE_PREFIX_RE = re.compile(
    r"^84(?:3[2-9]|5[25689]|7[06789]|8[1-9]|9[0-9])\d{7}$"
)
TEMPLATE_ID_RE = re.compile(r"^\d{4,12}$")
TRACKING_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,48}$")
USER_ID_RE = re.compile(r"^\d{6,30}$")

ZNS_UNIT_COST_VND: dict[str, int] = {
    "otp": 220,
    "order_update": 300,
    "rating": 250,
    "post_purchase": 350,
}

TEMPLATE_PARAM_LIMITS: dict[str, int] = {
    "otp": 10,
    "order_code": 30,
    "code": 30,
    "date": 30,
    "time": 30,
    "amount": 30,
    "price": 30,
    "expire_minutes": 10,
    "customer_name": 50,
    "name": 50,
    "status": 50,
    "note": 200,
    "description": 200,
}
DEFAULT_PARAM_LIMIT = 200


def normalize_vn_phone(raw_phone: str) -> str:
    """Normalize a Vietnam mobile number to 84xxxxxxxxx format."""
    if not isinstance(raw_phone, str):
        raise ValueError("Phone must be a string.")
    digits = re.sub(r"[^\d]", "", raw_phone.strip())
    if digits.startswith("0") and len(digits) == 10:
        digits = "84" + digits[1:]
    elif digits.startswith("84") and len(digits) == 11:
        pass
    else:
        raise ValueError(
            f"Invalid Vietnam phone length or prefix: {raw_phone!r}"
        )

    if not VN_MOBILE_PREFIX_RE.match(digits):
        raise ValueError(
            f"Unsupported Vietnam mobile carrier prefix: {digits!r}"
        )
    return digits


def validate_zns_message(
    msg: dict[str, Any], index: int, default_mode: str = "production"
) -> dict[str, Any]:
    """Validate a single ZNS message object and compute its VND cost estimate."""
    errors: list[str] = []
    warnings: list[str] = []

    raw_phone = msg.get("phone", "")
    normalized_phone = ""
    try:
        normalized_phone = normalize_vn_phone(str(raw_phone))
    except ValueError as exc:
        errors.append(f"messages[{index}].phone: {exc}")

    template_id = str(msg.get("template_id", "")).strip()
    if not TEMPLATE_ID_RE.match(template_id):
        errors.append(
            f"messages[{index}].template_id: must be 4-12 digits, got {template_id!r}"
        )

    tracking_id = msg.get("tracking_id")
    if tracking_id is not None:
        if not isinstance(tracking_id, str) or not TRACKING_ID_RE.match(tracking_id):
            errors.append(
                f"messages[{index}].tracking_id: must be 1-48 chars [A-Za-z0-9_-]"
            )
    else:
        warnings.append(
            f"messages[{index}].tracking_id: missing recommended idempotency key"
        )

    mode = str(msg.get("mode", default_mode)).strip().lower()
    if mode not in {"development", "production"}:
        errors.append(
            f"messages[{index}].mode: expected 'development' or 'production', got {mode!r}"
        )

    template_data = msg.get("template_data")
    if not isinstance(template_data, dict) or not template_data:
        errors.append(f"messages[{index}].template_data: must be a non-empty object")
    else:
        for key, val in template_data.items():
            str_val = str(val)
            limit = TEMPLATE_PARAM_LIMITS.get(key, DEFAULT_PARAM_LIMIT)
            if not str_val.strip():
                errors.append(
                    f"messages[{index}].template_data.{key}: value cannot be empty"
                )
            elif len(str_val) > limit:
                errors.append(
                    f"messages[{index}].template_data.{key}: length {len(str_val)} exceeds max {limit}"
                )

    msg_type = str(msg.get("message_type", "order_update")).strip().lower()
    if msg_type not in ZNS_UNIT_COST_VND:
        errors.append(
            f"messages[{index}].message_type: unsupported type {msg_type!r} "
            f"(expected one of {sorted(ZNS_UNIT_COST_VND)})"
        )
        unit_cost = 0
    else:
        unit_cost = ZNS_UNIT_COST_VND[msg_type]

    billable = mode != "development"
    estimated_cost = unit_cost if billable else 0

    return {
        "index": index,
        "valid": len(errors) == 0,
        "normalized_phone": normalized_phone,
        "template_id": template_id,
        "tracking_id": tracking_id or "",
        "message_type": msg_type,
        "mode": mode,
        "billable": billable,
        "unit_cost_vnd": unit_cost,
        "estimated_cost_vnd": estimated_cost,
        "errors": errors,
        "warnings": warnings,
    }


def validate_oa_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Validate a Zalo OA v3 CS/Transaction/Promotion message payload."""
    errors: list[str] = []

    recipient = payload.get("recipient")
    if not isinstance(recipient, dict):
        errors.append("recipient: must be an object")
    else:
        user_id = str(recipient.get("user_id", "")).strip()
        if not USER_ID_RE.match(user_id):
            errors.append("recipient.user_id: must be a numeric string (6-30 digits)")

    message = payload.get("message")
    if not isinstance(message, dict):
        errors.append("message: must be an object")
    else:
        text = message.get("text")
        attachment = message.get("attachment")
        if text is None and attachment is None:
            errors.append("message: must include 'text' or 'attachment'")
        if text is not None and (not isinstance(text, str) or len(text) > 2000):
            errors.append("message.text: must be a string <= 2000 chars")
        if attachment is not None:
            if not isinstance(attachment, dict):
                errors.append("message.attachment: must be an object")
            else:
                att_type = attachment.get("type")
                if att_type not in {"template", "file", "image"}:
                    errors.append(
                        f"message.attachment.type: unsupported type {att_type!r}"
                    )
                att_payload = attachment.get("payload")
                if not isinstance(att_payload, dict):
                    errors.append("message.attachment.payload: must be an object")
                elif att_type == "template":
                    tpl_type = att_payload.get("template_type")
                    allowed_tpl = {
                        "transaction_order",
                        "transaction_billing",
                        "promotion",
                        "list",
                        "request_user_info",
                        "media",
                    }
                    if tpl_type not in allowed_tpl:
                        errors.append(
                            f"message.attachment.payload.template_type: unsupported {tpl_type!r}"
                        )
                    buttons = att_payload.get("buttons")
                    if buttons is not None:
                        if not isinstance(buttons, list) or len(buttons) > 5:
                            errors.append(
                                "message.attachment.payload.buttons: must be a list of <= 5 buttons"
                            )
                        else:
                            for idx, btn in enumerate(buttons):
                                if not isinstance(btn, dict) or not btn.get("title") or not btn.get("type"):
                                    errors.append(
                                        f"message.attachment.payload.buttons[{idx}]: requires 'title' and 'type'"
                                    )

    return {"valid": len(errors) == 0, "errors": errors}


def verify_webhook_signature(
    raw_body: str,
    signature_header: str,
    secret: str,
    app_id: str = "",
    timestamp: str = "",
) -> dict[str, Any]:
    """Verify Zalo X-ZEvent-Signature (mac=sha256(appId+data+timeStamp+secret) or sha256=HMAC)."""
    header = signature_header.strip()
    if header.startswith("mac="):
        provided = header[4:].strip().lower()
        base = f"{app_id}{raw_body}{timestamp}{secret}"
        expected = hashlib.sha256(base.encode("utf-8")).hexdigest().lower()
        scheme = "zalo-mac-sha256"
    elif header.startswith("sha256="):
        provided = header[7:].strip().lower()
        expected = (
            hmac.new(
                secret.encode("utf-8"),
                raw_body.encode("utf-8"),
                hashlib.sha256,
            )
            .hexdigest()
            .lower()
        )
        scheme = "hmac-sha256"
    else:
        return {
            "valid": False,
            "scheme": "unknown",
            "reason": "Signature header must start with 'mac=' or 'sha256='",
        }

    matched = hmac.compare_digest(provided, expected)
    return {
        "valid": matched,
        "scheme": scheme,
        "reason": "Signature verified" if matched else "Signature mismatch",
    }


def validate_batch_file(file_path: Path) -> dict[str, Any]:
    """Load and validate a ZNS batch JSON file."""
    data = json.loads(file_path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and "recipient" in data and "message" in data:
        oa_res = validate_oa_payload(data)
        return {
            "kind": "oa_v3_message",
            "file": str(file_path),
            "valid": oa_res["valid"],
            "errors": oa_res["errors"],
        }

    messages = data.get("messages", [])
    default_mode = str(data.get("default_mode", "production"))
    if not isinstance(messages, list) or not messages:
        return {
            "kind": "zns_batch",
            "file": str(file_path),
            "valid": False,
            "errors": ["Batch JSON must contain a non-empty 'messages' array."],
        }

    results = [
        validate_zns_message(msg, idx, default_mode=default_mode)
        for idx, msg in enumerate(messages)
    ]
    total_vnd = sum(item["estimated_cost_vnd"] for item in results)
    dev_count = sum(1 for item in results if item["mode"] == "development")
    valid = all(item["valid"] for item in results)

    return {
        "kind": "zns_batch",
        "file": str(file_path),
        "oa_id": str(data.get("oa_id", "")),
        "campaign_name": str(data.get("campaign_name", "")),
        "valid": valid,
        "total_messages": len(results),
        "development_messages": dev_count,
        "billable_messages": len(results) - dev_count,
        "estimated_total_vnd": total_vnd,
        "results": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate Zalo ZNS batch JSON, OA v3 payloads, and webhook signatures."
    )
    parser.add_argument(
        "input_file",
        nargs="?",
        help="Path to ZNS batch JSON or OA v3 payload JSON",
    )
    parser.add_argument(
        "--file",
        dest="flag_file",
        help="Alternative flag to specify input JSON file",
    )
    parser.add_argument(
        "--verify-webhook",
        action="store_true",
        help="Verify a Zalo webhook signature instead of validating a JSON file",
    )
    parser.add_argument("--body", default="", help="Raw webhook JSON body")
    parser.add_argument("--signature", default="", help="X-ZEvent-Signature value")
    parser.add_argument("--secret", default="OA_APP_SECRET_PLACEHOLDER", help="App secret")
    parser.add_argument("--app-id", default="", help="Zalo App ID for mac= scheme")
    parser.add_argument("--timestamp", default="", help="Zalo timestamp for mac= scheme")
    parser.add_argument("--json", action="store_true", help="Output compact JSON")
    args = parser.parse_args()

    if args.verify_webhook:
        res = verify_webhook_signature(
            raw_body=args.body,
            signature_header=args.signature,
            secret=args.secret,
            app_id=args.app_id,
            timestamp=args.timestamp,
        )
        print(json.dumps(res, indent=None if args.json else 2))
        return 0 if res["valid"] else 1

    target = args.flag_file or args.input_file
    if not target:
        parser.print_help()
        return 2

    path = Path(target)
    if not path.is_file():
        print(json.dumps({"valid": False, "error": f"File not found: {path}"}), file=sys.stderr)
        return 1

    report = validate_batch_file(path)
    print(json.dumps(report, indent=None if args.json else 2))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
