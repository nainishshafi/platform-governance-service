# Platform Governance Service - Specification (source of truth)

Workflow: **spec -> executable scenarios -> failing tests -> implementation**.
- Requirements below are the contract. Each REQ is realised by Gherkin scenarios tagged `@REQ-nnn` in `specs/features/`.
- The public API surface is pinned in `specs/contract.json` (API-first); a contract test diffs it against the generated OpenAPI.
- Source files declare `# Implements: REQ-nnn`; `tests/test_spec_traceability.py` fails if any REQ lacks a scenario or implementation.

| ID | Requirement | Feature file |
|---|---|---|
| REQ-001 | Every governance route rejects a missing/invalid `X-API-Key` with 401. Rejections carry `WWW-Authenticate: ApiKey`. Only `/health` is public; interactive docs (`/docs`, `/openapi.json`) and the `/` redirect exist only when docs are explicitly enabled. | `authentication.feature` |
| REQ-002 | Secret scan detects AWS keys, private keys, GitLab tokens, high-entropy credentials; redacts values; ignores placeholders and secret references. | `secret_scan.feature` |
| REQ-003 | Config audit reports CONFIG_DRIFT, PLAINTEXT_SECRET, PROD_DEBUG_ENABLED, PROD_INSECURE_URL (the DEBUG key is matched case-insensitively); `compliant` is false on any high finding. Keys ending in _TTL, _SECONDS, _ENABLED, _MINUTES or _LENGTH are not treated as secrets. | `config_audit.feature` |
| REQ-004 | Pipeline render returns GitLab CI YAML per language with build, test and real Gitleaks, Nexus IQ and SonarQube jobs (no echo placeholders; they fail if their CI variables are unset); prod deploy is manual; unknown language or duplicate deploy environments return 422. | `pipeline.feature` |
| REQ-005 | Traceability reports per-REQ code/test files, untested/unimplemented lists and coverage %. | `traceability.feature` |
| REQ-006 | Governance actions are audited with a hashed actor id; raw keys never appear. If `PLATFORM_AUDIT_FILE` is set, entries are also appended as JSON lines. | `audit.feature` |
| REQ-008 | Resource safety: request bodies above `max_request_bytes` return 413 before parsing; secret scanning runs in linear time (a 200 KB pathological line scans in under 1 second). | `secret_scan.feature` |
| REQ-009 | Per-client rate limiting on governed routes: over-limit requests return 429 with `Retry-After`; `0` disables. | `authentication.feature` |
| REQ-007 | Oversized or too many blobs return 413. | `secret_scan.feature` |