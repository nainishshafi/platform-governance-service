"""Typed dependency providers: the only place that reads the app-state composition root."""
from __future__ import annotations

from fastapi import Request

from .config import Settings
from .core.audit_log import AuditLog
from .core.rate_limit import RateLimiter


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_audit(request: Request) -> AuditLog:
    return request.app.state.audit


def get_limiter(request: Request) -> RateLimiter:
    return request.app.state.limiter