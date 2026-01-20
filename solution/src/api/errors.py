from datetime import UTC, datetime
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from domain.errors import ApiError, AppError, ErrorCode


UNKNOWN_ERROR_MESSAGE = "Unknown error"
ERROR_CODES_BY_STATUS: dict[int, ErrorCode] = {
    400: ErrorCode.BAD_REQUEST,
    401: ErrorCode.UNAUTHORIZED,
    403: ErrorCode.FORBIDDEN,
    404: ErrorCode.NOT_FOUND,
    405: ErrorCode.BAD_REQUEST,
    409: ErrorCode.CONFLICT,
    422: ErrorCode.VALIDATION_FAILED,
    423: ErrorCode.USER_INACTIVE,
    500: ErrorCode.INTERNAL_SERVER_ERROR,
    501: ErrorCode.INTERNAL_SERVER_ERROR,
}



def get_trace_id(request: Request) -> str:
    # TODO: possibly add middleware to generate trace_id for each request
    
    trace_id = str(uuid4())
    return trace_id


def _resolve_code(status_code: int, explicit_code: ErrorCode | None = None) -> ErrorCode:
    if explicit_code is not None:
        return explicit_code
    return ERROR_CODES_BY_STATUS.get(status_code, ErrorCode.INTERNAL_SERVER_ERROR)


def setup_error_handlers(app: FastAPI):
    """Setup reusable error handlers for the app."""

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        payload = ApiError(
            code=exc.code,
            message=exc.message,
            traceId=get_trace_id(request),
            timestamp=datetime.now(UTC),
            path=request.url.path,
            details=exc.details,
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=payload.model_dump(by_alias=True, exclude_none=True),
        )

    @app.exception_handler(HTTPException)
    async def fastapi_http_exception_handler(request: Request, exc: HTTPException):
        details: dict | None = None
        explicit_code: ErrorCode | None = None

        if isinstance(exc.detail, str):
            message = exc.detail
        elif isinstance(exc.detail, dict):
            message = exc.detail.get("message", UNKNOWN_ERROR_MESSAGE)
            details = exc.detail.get("details")
            code_value = exc.detail.get("code")
            if isinstance(code_value, ErrorCode):
                explicit_code = code_value
            elif isinstance(code_value, str):
                try:
                    explicit_code = ErrorCode(code_value)
                except ValueError:
                    explicit_code = None
        else:
            message = str(exc.detail) if exc.detail else UNKNOWN_ERROR_MESSAGE

        error_code = _resolve_code(exc.status_code, explicit_code)
        payload = ApiError(
            code=error_code,
            message=message,
            traceId=get_trace_id(request),
            timestamp=datetime.now(UTC),
            path=request.url.path,
            details=details,
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=payload.model_dump(by_alias=True, exclude_none=True),
        )

