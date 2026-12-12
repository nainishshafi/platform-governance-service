# Implements: REQ-001, REQ-008, REQ-009
"""Composition root. Run with: uvicorn --factory platform_governance.main:create_app"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import JSONResponse, RedirectResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from .config import Settings
from .core.audit_log import AuditLog
from .core.rate_limit import RateLimiter
from .routers import governance


class _BodyTooLarge(Exception):
    """Raised when a streamed/chunked request body exceeds max_request_bytes."""


class _BodySizeLimitMiddleware:
    """Enforce max_request_bytes for both Content-Length and chunked requests."""

    def __init__(self, app: ASGIApp, max_bytes: int) -> None:
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        headers = dict(scope.get("headers", ()))
        raw_len = headers.get(b"content-length")
        if raw_len is not None and raw_len.isdigit() and int(raw_len) > self.max_bytes:
            resp = JSONResponse({"detail": "Request body too large"}, status_code=413)
            await resp(scope, receive, send)
            return

        received = 0
        too_large = False

        async def limited_receive() -> Message:
            nonlocal received, too_large
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > self.max_bytes:
                    too_large = True
                    raise _BodyTooLarge()
            return message

        async def guarded_send(message: Message) -> None:
            if not too_large:
                await send(message)

        try:
            await self.app(scope, limited_receive, guarded_send)
        except _BodyTooLarge:
            pass
        if too_large:
            resp = JSONResponse({"detail": "Request body too large"}, status_code=413)
            await resp(scope, receive, send)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    docs = settings.docs_enabled
    app = FastAPI(title="Platform Governance Service", version="0.1.0",
                  docs_url="/docs" if docs else None, redoc_url=None,
                  openapi_url="/openapi.json" if docs else None)
    app.state.settings = settings
    app.state.audit = AuditLog(settings.audit_max, settings.audit_file)
    app.state.limiter = RateLimiter(settings.rate_limit_per_minute)
    app.include_router(governance.router)
    app.add_middleware(_BodySizeLimitMiddleware, max_bytes=settings.max_request_bytes)

    if docs:
        @app.get("/", include_in_schema=False)
        def root() -> RedirectResponse:
            return RedirectResponse("/docs")

    @app.get("/health", tags=["ops"])
    def health() -> dict:
        return {"status": "ok"}

    return app