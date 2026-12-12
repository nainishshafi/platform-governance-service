# Platform Governance Service

> **Note:** This is a reference/portfolio project built in **~1 hour** based on a **Senior Platform Software Engineer (DevSecOps & AI-Assisted Engineering)** job description to demonstrate a working core implementation in **Python / FastAPI** alongside architectural documentation for the supporting technologies listed in the JD.

## Overview

1. Teams submit files, per-environment config, or specs to a REST API (rate limited, API-key protected on every governed route).
2. The service scans for secrets (Gitleaks-style, redacted output), audits config drift / plaintext secrets / unsafe prod settings, renders reusable GitLab CI templates for Python, Java, .NET and Node.js (real Gitleaks, Nexus IQ and SonarQube jobs), and checks requirement-to-code-to-test traceability.
3. Every action is stored in a bounded audit trail with a hashed actor id, optionally persisted as JSON lines.

## Spec-Driven Workflow

Spec first: [specs/spec.md](specs/spec.md) (requirements REQ-001..009) -> Gherkin scenarios in [specs/features/](specs/features) tagged `@REQ-nnn` -> [specs/contract.json](specs/contract.json) API contract -> pytest-bdd step bindings in `tests/test_features.py` -> implementation tagged `# Implements: REQ-nnn`. `tests/test_spec_traceability.py` and `tests/test_contract.py` gate the build.

## Built-In Tools / Capabilities

| Endpoint | Purpose | Auth | Input |
|---|---|---|---|
| `POST /scan/secrets` | Shift-left secret detection | `X-API-Key` | `files: {path: content}` (size/count limited) |
| `POST /config/audit` | Drift, plaintext secrets, prod debug/http | `X-API-Key` | `environments: {env: {KEY: value}}` |
| `POST /pipeline/render` | GitLab CI template with build/test and fail-closed Gitleaks/Nexus IQ/SonarQube jobs | `X-API-Key` | `language`, `deploy_environments` |
| `POST /spec/trace` | REQ-nnn traceability across spec, code, tests | `X-API-Key` | `spec`, `code`, `tests` |
| `GET /audit` | Recent governance actions | `X-API-Key` | `limit` |
| `GET /health` | Liveness | none | - |

Cross-cutting: per-client rate limiting (429 + `Retry-After`), request-body cap (413), `WWW-Authenticate` on 401, optional JSONL audit persistence, and interactive docs disabled unless `PLATFORM_ENABLE_DOCS=true`. Settings: [.env.example](.env.example).

## Tech Stack

### Core Implementation (Runnable)
- **Python 3.10+ / FastAPI / Pydantic v2**: API, validation, OpenAPI (Swagger at `/docs`)
- **Testing**: pytest, pytest-bdd (Gherkin specs in `specs/features`), FastAPI TestClient, OpenAPI contract test (38 tests, ~0.76s)

### Supporting & Sub-Technologies (Documented)
- [docs/01-claude-code-ai-workflows.md](docs/01-claude-code-ai-workflows.md)
- [docs/02-spec-kit-sdd-bdd-tdd.md](docs/02-spec-kit-sdd-bdd-tdd.md)
- [docs/03-gitlab-ci-cd.md](docs/03-gitlab-ci-cd.md)
- [docs/04-shift-left-security-testing.md](docs/04-shift-left-security-testing.md)
- [docs/05-secrets-and-config-management.md](docs/05-secrets-and-config-management.md)
- [docs/06-iac-containers-and-platforms.md](docs/06-iac-containers-and-platforms.md)
- [docs/07-other-stacks-java-dotnet-node.md](docs/07-other-stacks-java-dotnet-node.md)
- [docs/08-sonarqube-nexus-and-compliance.md](docs/08-sonarqube-nexus-and-compliance.md)

## How Key JD Capabilities Work (Core Integration)

1. **Spec-driven development**: requirements in [specs/spec.md](specs/spec.md) drive Gherkin scenarios, an API contract and a traceability gate ([docs/02](docs/02-spec-kit-sdd-bdd-tdd.md)).
2. **Safe AI-assisted workflows**: AI-generated diffs must pass `/scan/secrets` and `/config/audit` plus human review ([docs/01](docs/01-claude-code-ai-workflows.md)).
3. **Traceability as a service**: `/spec/trace` lets other teams check REQ ids across their spec, code and tests ([docs/02](docs/02-spec-kit-sdd-bdd-tdd.md)).
4. **Reusable CI/CD**: `/pipeline/render` emits templates with Gitleaks, Nexus IQ and SonarQube gates ([docs/03](docs/03-gitlab-ci-cd.md)).
5. **Secrets standardisation**: only references (`vault://`, `aws-sm://`, `ssm://`, `eso://`) are accepted for sensitive keys ([docs/05](docs/05-secrets-and-config-management.md)).

## Architecture

A single-process monolith with a lightweight hexagonal layout (see [ADR 0001](docs/adr/0001-single-process-monolith.md)): pure logic in `core/`, HTTP adapter in `routers/`, typed providers in `dependencies.py`, composition root in `main.py`.

```mermaid
flowchart LR
    Client --> MW["Body-size middleware"] --> RL["Rate limit + API key"] --> R["routers/governance"]
    R --> Core["core/: scanner, config audit, pipeline, traceability"]
    R --> Audit[("Audit ring buffer + optional JSONL")]
    Core -. "documented" .-> GitLab["GitLab CI/CD"]
    Core -. "documented" .-> Vault["Vault / ESO / AWS SM / SSM"]
    Core -. "documented" .-> K8s["Docker / OpenShift / Terraform"]
    Core -. "documented" .-> Sonar["SonarQube / Nexus"]
```

## Project Structure

```text
platform-governance-service/
├── src/platform_governance/
│   ├── main.py            # composition root (create_app factory, body-size middleware)
│   ├── config.py          # Settings.from_env
│   ├── dependencies.py    # typed providers over app.state
│   ├── security.py        # rate limit + API-key auth
│   ├── schemas.py         # request models
│   ├── routers/           # governance endpoints
│   └── core/              # scanner, config_audit, pipeline, traceability, rate_limit, audit_log
├── specs/                 # spec.md, contract.json, features/*.feature
├── tests/                 # pytest-bdd steps, contract and traceability gates
├── docs/                  # sub-technology guides, adr/ decision records
├── .env.example
├── run.ps1
├── CV_SUMMARY.md
└── README.md
```

## Configuration

All settings are environment variables (see [.env.example](.env.example)).

| Variable | Default | Purpose |
|---|---|---|
| `PLATFORM_API_KEYS` | (required) | Comma-separated accepted `X-API-Key` values; empty means every request gets 401 |
| `PLATFORM_ENABLE_DOCS` | `false` | Serve `/docs` and `/openapi.json` (local dev only) |
| `PLATFORM_RATE_LIMIT_PER_MINUTE` | `120` | Per client address; `0` disables |
| `PLATFORM_MAX_BLOB_BYTES` / `PLATFORM_MAX_BLOBS` | `200000` / `100` | Per-file size and file count limits (413) |
| `PLATFORM_MAX_REQUEST_BYTES` | `1000000` | Request body cap enforced on `Content-Length` and streamed bodies (413) |
| `PLATFORM_AUDIT_MAX` / `PLATFORM_AUDIT_FILE` | `500` / unset | Ring-buffer size; optional JSONL audit file |

## Getting Started

### Installation & Setup (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

### Running the Application
```powershell
.\run.ps1              # or .\run.ps1 -Port 8001
# or manually:
$env:PLATFORM_API_KEYS = "change-me-local-key"; $env:PLATFORM_ENABLE_DOCS = "true"
.\.venv\Scripts\python.exe -m uvicorn --factory platform_governance.main:create_app --app-dir src --port 8000
```
Open http://localhost:8000/docs (docs enabled) and authorize with `X-API-Key`.

Quick check:
```powershell
curl.exe -s -X POST http://localhost:8000/config/audit -H "X-API-Key: change-me-local-key" -H "Content-Type: application/json" -d '{\"environments\":{\"prod\":{\"DB_PASSWORD\":\"aws-sm://db\"}}}'
```

### Running Tests
(Spec scenarios, API contract, traceability gate and unit tests — 38 tests passing in ~0.76s.)
```powershell
.\.venv\Scripts\pytest.exe -v
```
