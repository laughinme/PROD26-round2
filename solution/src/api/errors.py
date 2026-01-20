from datetime import UTC, datetime
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from domain.errors import ApiError, AppError, ErrorCode, UNKNOWN_ERROR_MESSAGE, ERROR_CODES_BY_STATUS


def get_trace_id(request: Request) -> str:
    # TODO: possibly add middleware to generate trace_id for each request
    
    trace_id = str(uuid4())
    return trace_id


def _resolve_code(status_code: int, specified_code: ErrorCode | None = None) -> ErrorCode:
    if specified_code is not None: return specified_code
    return ERROR_CODES_BY_STATUS.get(status_code, ErrorCode.INTERNAL_SERVER_ERROR)


def setup_error_handlers(app: FastAPI):
    """Setup reusable error handlers for the app."""

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        print(f"AppError: {exc}")
        payload = ApiError(
            code=exc.code or _resolve_code(exc.status_code),
            message=exc.message,
            traceId=get_trace_id(request),
            timestamp=datetime.now(UTC),
            path=request.url.path,
            details=exc.details,
        )
        return JSONResponse(
            content=payload.model_dump(mode="json", by_alias=True, exclude_none=True),
            status_code=exc.status_code,
        )

    # @app.exception_handler(HTTPException)
    # async def fastapi_http_exception_handler(request: Request, exc: HTTPException):
    #     details: dict | None = None
    #     specified_code: ErrorCode | None = None

    #     if isinstance(exc.detail, str):
    #         message = exc.detail
    #     elif isinstance(exc.detail, dict):
    #         message = exc.detail.get("message", UNKNOWN_ERROR_MESSAGE)
    #         details = exc.detail.get("details")
    #         code_value = exc.detail.get("code")
    #         if isinstance(code_value, ErrorCode):
    #             specified_code = code_value
    #         elif isinstance(code_value, str):
    #             try:
    #                 specified_code = ErrorCode(code_value)
    #             except ValueError:
    #                 specified_code = None
    #     else:
    #         message = str(exc.detail) if exc.detail else UNKNOWN_ERROR_MESSAGE

    #     error_code = _resolve_code(exc.status_code, specified_code)
    #     payload = ApiError(
    #         code=error_code,
    #         message=message,
    #         traceId=get_trace_id(request),
    #         timestamp=datetime.now(UTC),
    #         path=request.url.path,
    #         details=details,
    #     )
    #     return JSONResponse(
    #         status_code=exc.status_code,
    #         content=payload.model_dump(mode="json", by_alias=True, exclude_none=True),
    #     )
        
    @app.exception_handler(Exception)
    async def fallback_exception_handler(request: Request, exc: Exception):
        message = UNKNOWN_ERROR_MESSAGE
        payload = ApiError(
            code=ErrorCode.INTERNAL_SERVER_ERROR,
            message=message,
            traceId=get_trace_id(request),
            timestamp=datetime.now(UTC),
            path=request.url.path,
        )
        return JSONResponse(
            status_code=500,
            content=payload.model_dump(mode="json", by_alias=True, exclude_none=True),
        )
