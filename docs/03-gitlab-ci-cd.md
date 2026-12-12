# GitLab CI/CD Templates — Architecture & Integration Guide

## Why It Appears in the Job Description
Reusable pipeline templates embedding builds, tests, quality checks and security scans, with auditable branch and release management.

## How It Connects to the Core Solution
- **Integration Boundary**: `core/pipeline.py` and `POST /pipeline/render` generate per-language templates with pinned scanner images (`zricethezav/gitleaks:v8.18.4`, `sonarsource/sonar-scanner-cli:5.0.1`).
- **Data Flow / Trigger**: Teams `include:` the template (add `pytest` to run the pytest-bdd specs and traceability gate) from a central project; the pipeline runs build, test, security and gated deploy stages.

## Production Design & Configuration
```yaml
include:
  - project: platform/ci-templates
    ref: v1.4.0
    file: /python.gitlab-ci.yml
```

## Best Practices
- **Pin template versions** with tags, not branches.
- **Protected branches/tags**: prod deploys only from tags, manual approval.
- **Fail closed**: security jobs are blocking and exit non-zero when `SONAR_HOST_URL` / `IQ_*` variables are missing.
- **Cache and artifacts** with explicit expiry.

## Trade-offs & When to Introduce It
- **Keep local/simple when**: one or two repos.
- **Adopt it when**: many repos must share one hardened pipeline.