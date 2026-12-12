# Shift-Left Security & Automated Testing — Architecture & Integration Guide

## Why It Appears in the Job Description
Security and testing (unit, integration, API, contract, E2E) are built into development, with code/security reviews, root-cause analysis and remediation.

## How It Connects to the Core Solution
- **Integration Boundary**: `core/secret_scanner.py` and `POST /scan/secrets`; pytest suite in `tests/` demonstrates unit and API tests.
- **Data Flow / Trigger**: Pre-commit hook and CI call scanner; findings are redacted and returned with rule id and line.

## Production Design & Configuration
Implemented here: BDD acceptance scenarios (`pytest-bdd`), core unit tests (`tests/test_unit_core.py`, `tests/test_unit_traceability.py`), an OpenAPI contract test (`tests/test_contract.py`), a spec traceability gate (`tests/test_spec_traceability.py`), and staged pre-commit security scanning (`scan-staged.py`). Documented extensions: Schemathesis fuzzing and Playwright E2E in a staging environment.

## Best Practices
- **Scan before commit and in CI** (defence in depth).
- **Never echo secrets** in findings or logs.
- **Triage SLAs** by severity; track in the issue tracker.
- **Blameless RCA** for each escaped defect.

## Trade-offs & When to Introduce It
- **Keep local/simple when**: early prototypes.
- **Adopt it when**: any code touches regulated or production data.