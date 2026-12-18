#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

BATCH_FILE="${1:-${REPO_ROOT}/templates/sample-zns-batch.json}"
PYTHON_BIN="${PYTHON_BIN:-python3}"

if ! command -v "${PYTHON_BIN}" >/dev/null 2>&1; then
  PYTHON_BIN="python"
fi

echo "==> [1/3] Validating ZNS batch & estimating VND cost: ${BATCH_FILE}"
"${PYTHON_BIN}" "${SCRIPT_DIR}/zns_validator.py" "${BATCH_FILE}"

if command -v node >/dev/null 2>&1; then
  echo "==> [2/3] Building sample OA v3 transaction payload"
  node "${SCRIPT_DIR}/oa_payload_builder.ts" --type transaction --order-code DH-2026-0001

  echo "==> [3/3] Running Zalo webhook verifier self-test"
  node "${SCRIPT_DIR}/webhook_verifier.js" --self-test
else
  echo "Warning: node not found; skipping TS/JS checks." >&2
fi
