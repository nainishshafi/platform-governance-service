# Usage: .\run.ps1 [-Port 8000]   (creates .venv on first run, then starts the API)
param([int]$Port = 8000)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (-not (Test-Path .venv)) {
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -e ".[dev]"
}
$env:PLATFORM_ENABLE_DOCS = "true"   # local dev only
if (-not $env:PLATFORM_API_KEYS) { $env:PLATFORM_API_KEYS = "change-me-local-key" }
.\.venv\Scripts\python.exe -m uvicorn --factory platform_governance.main:create_app --app-dir src --port $Port