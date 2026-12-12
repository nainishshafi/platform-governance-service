# Claude Code & AI-Assisted Workflows — Architecture & Integration Guide

## Why It Appears in the Job Description
The role must embed Claude Code in daily analysis, coding, refactoring, testing and documentation with strict human review and security validation, and make those practices reusable by other teams.

## How It Connects to the Core Solution
- **Integration Boundary**: `/scan/secrets` and `/config/audit` act as automated guardrails an AI-generated diff must pass before human review.
- **Data Flow / Trigger**: Developer prompts Claude Code -> change is committed -> CI calls the governance API / gitleaks -> human reviewer approves.

## Production Design & Configuration
```markdown
# CLAUDE.md (repo root, shared template)
- Follow clean architecture; no business logic in routers.
- Never write secrets; use vault://, aws-sm:// or ssm:// references.
- Start from specs/spec.md: add or change the REQ and its Gherkin scenario first, then implement.
- Every change references a REQ-nnn id and ships with a test.
- Run: pytest -q && gitleaks detect --redact before proposing a commit.
```
```mermaid
flowchart LR
    Dev --> CC[Claude Code] --> PR[Merge Request] --> CI[GitLab CI gates] --> Human[Human + security review]
```

## Best Practices
- **Human-in-the-loop**: AI output is never merged without reviewer approval (CODEOWNERS + protected branches).
- **Context engineering**: Keep CLAUDE.md, specs and ADRs small, current and versioned.
- **Least privilege**: Give the agent no production credentials; read-only scope for secrets stores.
- **Prompt hygiene**: Never paste real secrets or PII into prompts; scan transcripts and diffs.

## Trade-offs & When to Introduce It
- **Keep local/simple when**: a single team experiments informally.
- **Adopt it when**: multiple teams need consistent, auditable AI usage.