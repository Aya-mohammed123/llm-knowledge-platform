# app/api/middleware/security_middleware.py
from __future__ import annotations
import time
import uuid
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.utils.logging import get_logger
from app.core.security.sanitize import sanitize_user_message
from app.core.security.rate_limit import InMemoryRateLimiter

logger = get_logger(__name__)

class SecurityMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, limiter: InMemoryRateLimiter | None = None) -> None:
        super().__init__(app)
        self.limiter = limiter

    async def dispatch(self, request: Request, call_next):
        # request id
        req_id = request.headers.get("x-request-id") or str(uuid.uuid4())
        request.state.request_id = req_id

        # rate limit (by client IP)
        if self.limiter is not None:
            client_ip = request.client.host if request.client else "unknown"
            key = f"{client_ip}:{request.url.path}"
            allowed, remaining, reset_in = self.limiter.allow(key)
            if not allowed:
                return JSONResponse(
                    status_code=429,
                    content={
                        "error": "rate_limited",
                        "message": "Too many requests. Try again later.",
                        "request_id": req_id,
                        "reset_in_seconds": reset_in,
                    },
                    headers={
                        "X-Request-Id": req_id,
                        "X-RateLimit-Remaining": str(remaining),
                        "X-RateLimit-Reset": str(reset_in),
                    },
                )

        # sanitize user text ONLY for endpoints that have "message" in JSON
        # (keep it simple: try parse json, if fails skip)
        if request.method in ("POST", "PUT", "PATCH"):
            try:
                body = await request.json()
                if isinstance(body, dict) and "message" in body and isinstance(body["message"], str):
                    res = sanitize_user_message(body["message"])
                    if res.blocked:
                        return JSONResponse(
                            status_code=400,
                            content={
                                "error": "bad_input",
                                "reason": res.reason,
                                "message": "Input rejected for safety. Rephrase your request.",
                                "request_id": req_id,
                            },
                            headers={"X-Request-Id": req_id},
                        )
                    body["message"] = res.cleaned
                    request._json = body  # Starlette trick: keep sanitized body available
            except Exception:
                pass

        start = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = int((time.perf_counter() - start) * 1000)

        response.headers["X-Request-Id"] = req_id
        response.headers["X-Response-Time-ms"] = str(elapsed_ms)
        return response
