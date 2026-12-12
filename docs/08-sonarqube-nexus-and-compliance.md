# SonarQube, Nexus Repository/IQ & Regulated Environments — Architecture & Integration Guide

## Why It Appears in the Job Description
Preferred exposure to quality gates, artifact/dependency governance and regulated (financial and public sector) delivery.

## How It Connects to the Core Solution
- **Integration Boundary**: The `security` stage in generated pipelines runs fail-closed Gitleaks (`v8.18.4`), SonarQube (`5.0.1`), and Nexus IQ jobs; `/audit` provides an action trail.
- **Data Flow / Trigger**: Generated pipelines run real `sonar-scanner` (needs `SONAR_HOST_URL`) and Nexus IQ CLI (needs `IQ_SERVER_URL`, `IQ_AUTH`, `IQ_CLI_JAR`) jobs that fail closed when unconfigured. Pipeline publishes scan results; quality gate status blocks merge; Nexus proxies dependencies and evaluates policy.

## Production Design & Configuration
```mermaid
flowchart LR
    CI --> Sonar[SonarQube gate]
    CI --> IQ[Nexus IQ policy]
    CI --> Nexus[Nexus repository]
    CI --> Audit[Audit trail]
```
Map controls (access, change management, secrets, logging) to the applicable regulatory baselines in a traceable controls matrix.

## Best Practices
- **Quality gate on new code** only to avoid legacy deadlock.
- **Proxy all dependencies** through the repository manager.
- **Evidence by default**: pipelines archive scan reports.
- **Segregation of duties** for release approval.

## Trade-offs & When to Introduce It
- **Keep local/simple when**: small unregulated project.
- **Adopt it when**: audits require evidence and policy enforcement.