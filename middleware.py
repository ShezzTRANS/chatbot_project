"""
middleware.py — Request/response logging middleware.
"""

import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from logger import log


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000

        log.info(
            "%s %s → %s  (%.1f ms)",
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
        )

        response.headers["X-Process-Time-Ms"] = f"{duration_ms:.1f}"
        return response
