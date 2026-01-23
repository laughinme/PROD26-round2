import json
import logging
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class RequestResponseLoggerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        body_bytes = await request.body()
        request._body = body_bytes

        request_payload = _try_decode_body(body_bytes, request.headers.get("content-type"))
        logger.info(
            "Request %s %s payload=%s",
            request.method,
            request.url.path,
            request_payload,
        )

        response = await call_next(request)

        response_body = b""
        async for chunk in response.body_iterator:
            response_body += chunk

        response_payload = _try_decode_body(response_body, response.media_type)
        logger.info(
            "Response %s %s status=%s payload=%s",
            request.method,
            request.url.path,
            response.status_code,
            response_payload,
        )

        return Response(
            content=response_body,
            status_code=response.status_code,
            headers=dict(response.headers),
            media_type=response.media_type,
            background=response.background,
        )


def _try_decode_body(body: bytes, content_type: str | None) -> str | dict:
    if not body:
        return ""
    if content_type and "application/json" in content_type:
        try:
            return json.loads(body.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return body.decode("utf-8", errors="replace")
    return body.decode("utf-8", errors="replace")
