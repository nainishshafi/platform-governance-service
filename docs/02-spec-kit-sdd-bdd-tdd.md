# Spec-Kit, SDD, BDD/TDD & API-first - Architecture & Integration Guide

## Why It Appears in the Job Description
Requirements must become living, testable specifications with end-to-end traceability across code, contracts and tests (Spec-Kit / specification-driven development, API-first, BDD, TDD).

## How It Is Implemented in This Project
The project follows **spec -> scenarios -> failing tests -> implementation**:

| Stage | Artifact | Where |
|---|---|---|
| 1. Requirements | REQ-001..009, one row each | `specs/spec.md` |
| 2. API contract (API-first) | Pinned paths and methods | `specs/contract.json` |
| 3. Executable scenarios (BDD) | Gherkin, tagged `@REQ-nnn` | `specs/features/*.feature` |
| 4. Step bindings | pytest-bdd steps against the real app | `tests/test_features.py` |
| 5. Red phase (TDD) | Suite fails with no implementation | verified during the build |
| 6. Implementation | Files declare `# Implements: REQ-nnn` | `src/platform_governance/` |
| 7. Gates (incl. orphan-tag and blanket-claim checks) | Contract diff + traceability | `tests/test_contract.py`, `tests/test_spec_traceability.py` |

```mermaid
flowchart LR
    Spec[specs/spec.md] --> Feat[Gherkin features @REQ]
    Spec --> Contract[contract.json]
    Feat --> Tests[pytest-bdd]
    Contract --> Tests
    Tests --> Impl[src Implements REQ]
    Impl --> Gate[traceability gate]
    Tests --> Gate
```

The same logic is exposed as `POST /spec/trace` (`core/traceability.py`) so other teams' pipelines can check their own specs, code and tests.

## Example Scenario
```gherkin
@REQ-003
Scenario: Secret references are compliant
  When I send POST /config/audit with a valid key and JSON:
    """
    {"environments": {"prod": {"DB_PASSWORD": "aws-sm://db"}}}
    """
  Then the JSON field "compliant" equals true
```

## Honest Scope Note
The implementation was first drafted from the job description and then constrained by the spec: it was removed, the red run was observed, and it was restored and made green. It was not regenerated from the spec alone. Spec-Kit's own tooling (constitution, plan, tasks, `/speckit.*` commands) is not bundled; the same stages are shown here with plain files and pytest-bdd.

## Best Practices
- **One ID scheme**: REQ-nnn in specs, scenario tags, source headers and commits.
- **Spec first**: change `spec.md` and the feature file before code; review specs like code.
- **Gate on traceability and contract**: fail the pipeline on untested or unimplemented requirements or on contract drift.
- **Keep scenarios declarative**: one behaviour per scenario, generic reusable steps.

## Trade-offs & When to Introduce It
- **Keep local/simple when**: scope is a single small service.
- **Adopt full Spec-Kit when**: several teams need auditable requirement-to-release traceability, with AI agents generating plans and tasks from the spec.