# AWS, Docker, Kubernetes/OpenShift, Terraform, Ansible — Architecture & Integration Guide

## Why It Appears in the Job Description
Improve Infrastructure-as-Code, automate manual processes and keep clear traceability between code, configuration and infrastructure across hybrid on-premises, OpenShift and AWS.

## How It Connects to the Core Solution
- **Integration Boundary**: The service ships as a container; `/health` is the probe target; configuration is injected via env (`config.py`).
- **Data Flow / Trigger**: Terraform provisions infrastructure, Ansible configures hosts, GitOps applies Kubernetes/OpenShift manifests.

## Production Design & Configuration
```dockerfile
FROM python:3.12-slim
RUN useradd -u 10001 app
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir .
USER 10001
CMD ["uvicorn", "--factory", "platform_governance.main:create_app", "--host", "0.0.0.0", "--port", "8000"]
```
OpenShift requires non-root arbitrary UIDs; avoid privileged ports and writable root paths.

## Best Practices
- **Immutable images** tagged by digest.
- **Remote state + locking** for Terraform; plan in MR, apply on merge.
- **Idempotent Ansible roles** tested with Molecule.
- **Resource limits and probes** on every workload.

## Trade-offs & When to Introduce It
- **Keep local/simple when**: single host demo.
- **Adopt it when**: multiple environments need reproducibility.