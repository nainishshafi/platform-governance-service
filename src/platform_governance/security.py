# Implements: REQ-001, REQ-009
"""Uniform rate limiting and API-key authentication applied to every governed router."""
from __future__ import annotations

import hashlib
import hmac

from fastapi import Depends, Header, HTTPException, Request, status

from .config import Settings
from .core.rate_limit import RateLimiter
from .dependencies import get_limiter, get_settings


def actor_id(key: str) -> str:
    """Stable, non-reversible actor label for audit records."""
    return "key-" + hashlib.sha256(key.encode()).hexdigest()[:8]


def rate_limit(request: Request, limiter: RateLimiter = Depends(get_limiter)) -> None:
    """Keyed by peer address; behind a proxy, configure the proxy to set the client address."""
    client = request.client.host if request.client else "unknown"
    if not limiter.allow(client):
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Rate limit exceeded", headers={"Retry-After": "60"})


def require_actor(settings: Settings = Depends(get_settings), x_api_key: str | None = Header(default=None)) -> str:
    if x_api_key:
        provided = hashlib.sha256(x_api_key.encode()).digest()
        matched_actor: str | None = None
        for known in settings.api_keys:
            known_digest = hashlib.sha256(known.encode()).digest()
            if hmac.compare_digest(known_digest, provided):
                matched_actor = "key-" + known_digest.hex()[:8]
        if matched_actor is not None:
            return matched_actor
    raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing or invalid X-API-Key",
                        headers={"WWW-Authenticate": "ApiKey"})