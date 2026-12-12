"""Governance endpoints. All routes are rate limited and require an API key (router-level)."""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import asdict
from itertools import chain
from typing import Any

from fastapi import APIRouter, Depends, HTTPException

from ..config import Settings
from ..core import config_audit, pipeline, secret_scanner, traceability
from ..core.audit_log import AuditLog
from ..dependencies import get_audit, get_settings
from ..schemas import (
    AuditTrailResponse,
    ConfigAuditRequest,
    ConfigAuditResponse,
    PipelineRequest,
    PipelineResponse,
    ScanRequest,
    ScanResponse,
    TraceRequest,
    TraceResponse,
)
from ..security import rate_limit, require_actor

router = APIRouter(dependencies=[Depends(rate_limit), Depends(require_actor)])


# Implements: REQ-007
def _check_blobs(settings: Settings, texts: Iterable[str]) -> None:
    count = 0
    for text in texts:
        count += 1
        if count > settings.max_blobs or len(text.encode()) > settings.max_blob_bytes:
            raise HTTPException(413, "Too many files or file too large")


# Implements: REQ-002, REQ-006
@router.post("/scan/secrets", tags=["security"], summary="Gitleaks-style secret scan (redacted results)",
             response_model=ScanResponse)
def scan_secrets(body: ScanRequest, actor: str = Depends(require_actor), settings: Settings = Depends(get_settings),
                 audit: AuditLog = Depends(get_audit)) -> dict[str, Any]:
    _check_blobs(settings, body.files.values())
    findings = [asdict(f) for path, text in body.files.items() for f in secret_scanner.scan_text(path, text)]
    audit.record(actor, "scan.secrets", f"{len(body.files)} files, {len(findings)} findings")
    return {"clean": not findings, "findings": findings}


# Implements: REQ-003, REQ-006
@router.post("/config/audit", tags=["config"], summary="Audit config drift, plaintext secrets, unsafe prod settings",
             response_model=ConfigAuditResponse, response_model_exclude_none=True)
def audit_config(body: ConfigAuditRequest, actor: str = Depends(require_actor),
                 audit: AuditLog = Depends(get_audit)) -> dict[str, Any]:
    findings = config_audit.audit_environments(body.environments)
    audit.record(actor, "config.audit", f"{len(body.environments)} envs, {len(findings)} findings")
    return {"compliant": not any(f.severity == "high" for f in findings),
            "findings": [{k: v for k, v in asdict(f).items() if v is not None} for f in findings]}


# Implements: REQ-004, REQ-006
@router.post("/pipeline/render", tags=["ci-cd"], summary="Render a reusable GitLab CI template",
             response_model=PipelineResponse)
def render_pipeline(body: PipelineRequest, actor: str = Depends(require_actor),
                    audit: AuditLog = Depends(get_audit)) -> dict[str, Any]:
    audit.record(actor, "pipeline.render", body.language)
    return {"language": body.language, "gitlab_ci_yaml": pipeline.render_gitlab_ci(body.language, body.deploy_environments)}


# Implements: REQ-005, REQ-006
@router.post("/spec/trace", tags=["spec-driven"], summary="Requirement to code to test traceability",
             response_model=TraceResponse)
def trace_spec(body: TraceRequest, actor: str = Depends(require_actor), settings: Settings = Depends(get_settings),
               audit: AuditLog = Depends(get_audit)) -> dict[str, Any]:
    _check_blobs(settings, chain(body.tests.values(), body.code.values(), (body.spec,)))
    result = traceability.trace(body.spec, body.tests, body.code)
    audit.record(actor, "spec.trace", f"coverage {result['coverage_pct']}%")
    return result


# Implements: REQ-006
@router.get("/audit", tags=["audit"], summary="Recent governance actions", response_model=AuditTrailResponse)
def audit_trail(limit: int = 50, audit: AuditLog = Depends(get_audit)) -> dict[str, Any]:
    return {"entries": audit.recent(max(1, min(limit, 200)))}