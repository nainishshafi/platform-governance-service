# Config & Secrets: Vault, External Secrets Operator, AWS Secrets Manager, SSM — Architecture & Integration Guide

## Why It Appears in the Job Description
Audit and standardise application, deployment and secrets management across environments in line with financial and government compliance baselines.

## How It Connects to the Core Solution
- **Integration Boundary**: `core/config_audit.py` / `POST /config/audit` enforce that sensitive keys hold references (`vault://`, `aws-sm://`, `ssm://`, `eso://`) rather than values.
- **Data Flow / Trigger**: Config files contain references only; at deploy time ESO or the platform resolves them into runtime secrets.

## Production Design & Configuration
```yaml
apiVersion: external-secrets.io/v1beta1
kind: ExternalSecret
spec:
  refreshInterval: 1h
  secretStoreRef: {name: vault-backend, kind: ClusterSecretStore}
  target: {name: app-secrets}
  data:
    - secretKey: DB_PASSWORD
      remoteRef: {key: kv/app/db, property: password}
```
```mermaid
flowchart LR
    Git[Config refs in Git] --> ESO[External Secrets Operator] --> Vault[Vault / AWS SM / SSM] --> Pod
```
Use SSM Parameter Store for non-sensitive settings and Secrets Manager/Vault for secrets requiring rotation.

## Best Practices
- **Separate code, config, secrets** by lifecycle.
- **Rotate** secrets automatically; short TTL dynamic credentials in Vault.
- **Audit access** via store audit logs.
- **Detect drift** across environments continuously.

## Trade-offs & When to Introduce It
- **Keep local/simple when**: a few static settings.
- **Adopt it when**: multiple environments and compliance audits apply.