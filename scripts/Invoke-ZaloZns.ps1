<#
.SYNOPSIS
    Run Zalo OA v3 and ZNS validation, payload building, and webhook self-tests.
.DESCRIPTION
    Orchestrates zns_validator.py, oa_payload_builder.ts, and webhook_verifier.js
    for local verification of ZNS batches, OA v3 payloads, and X-ZEvent-Signature.
.PARAMETER BatchFile
    Path to a ZNS batch JSON file. Defaults to templates/sample-zns-batch.json.
.PARAMETER PythonExe
    Path to Python 3.12+ executable. Defaults to python.
#>
[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [string]$BatchFile = "",

    [Parameter()]
    [string]$PythonExe = "python"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot
if ([string]::IsNullOrWhiteSpace($BatchFile)) {
    $BatchFile = Join-Path $RepoRoot "templates\sample-zns-batch.json"
}

$ValidatorPy = Join-Path $PSScriptRoot "zns_validator.py"
$BuilderTs = Join-Path $PSScriptRoot "oa_payload_builder.ts"
$VerifierJs = Join-Path $PSScriptRoot "webhook_verifier.js"

Write-Host "==> [1/3] Validating ZNS batch: $BatchFile" -ForegroundColor Cyan
& $PythonExe $ValidatorPy $BatchFile
if ($LASTEXITCODE -ne 0) {
    throw "ZNS validation failed with exit code $LASTEXITCODE"
}

if (Get-Command node -ErrorAction SilentlyContinue) {
    Write-Host "==> [2/3] Building OA v3 transaction payload" -ForegroundColor Cyan
    & node $BuilderTs --type transaction --order-code DH-2026-0001
    if ($LASTEXITCODE -ne 0) {
        throw "oa_payload_builder.ts failed with exit code $LASTEXITCODE"
    }

    Write-Host "==> [3/3] Running webhook_verifier.js self-test" -ForegroundColor Cyan
    & node $VerifierJs --self-test
    if ($LASTEXITCODE -ne 0) {
        throw "webhook_verifier.js failed with exit code $LASTEXITCODE"
    }
}
else {
    Write-Warning "Node.js not found in PATH; skipping TS/JS steps."
}
