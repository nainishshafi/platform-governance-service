from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .core.pipeline import Language


class ScanRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    files: dict[str, str] = Field(..., examples=[{"app/settings.py": "API_TOKEN = 'k3Jd9xQ2vLm8Zp0W'"}])


class SecretFindingOut(BaseModel):
    rule: str
    path: str
    line: int
    redacted: str


class ScanResponse(BaseModel):
    clean: bool
    findings: list[SecretFindingOut]


class ConfigAuditRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    environments: dict[str, dict[str, str]] = Field(
        ..., examples=[{"dev": {"DB_PASSWORD": "vault://kv/app/db", "DEBUG": "true"},
                        "prod": {"DB_PASSWORD": "hunter2hunter2", "DEBUG": "true"}}])


class ConfigFindingOut(BaseModel):
    code: str
    severity: str
    detail: str
    key: str | None = None
    env: str | None = None


class ConfigAuditResponse(BaseModel):
    compliant: bool
    findings: list[ConfigFindingOut]


class PipelineRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    language: Language = "python"
    deploy_environments: list[Literal["dev", "uat", "prod"]] = Field(default=["dev", "prod"], max_length=3)

    @field_validator("deploy_environments")
    @classmethod
    def _unique(cls, v: list[str]) -> list[str]:
        if len(set(v)) != len(v):
            raise ValueError("deploy_environments must be unique")
        return v


class PipelineResponse(BaseModel):
    language: Language
    gitlab_ci_yaml: str


class TraceRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    spec: str = Field(..., examples=["REQ-001 Users can log in\nREQ-002 Sessions expire"])
    tests: dict[str, str] = Field(default_factory=dict, examples=[{"tests/test_login.py": "# REQ-001"}])
    code: dict[str, str] = Field(default_factory=dict, examples=[{"src/auth.py": "# REQ-001"}])


class TraceItemOut(BaseModel):
    tests: list[str]
    code: list[str]


class TraceResponse(BaseModel):
    requirements: dict[str, TraceItemOut]
    untested: list[str]
    unimplemented: list[str]
    coverage_pct: float


class AuditEntryOut(BaseModel):
    ts: str
    actor: str
    action: str
    summary: str


class AuditTrailResponse(BaseModel):
    entries: list[AuditEntryOut]