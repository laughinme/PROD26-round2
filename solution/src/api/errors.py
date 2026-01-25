from datetime import UTC, datetime
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from domain.errors import (
    ApiError,
    AppError,
    ErrorCode,
    UNKNOWN_ERROR_MESSAGE,
    FieldError,
    ValidationError,
    obtain_code,
)


def get_trace_id(request: Request) -> str:
    # TODO: possibly add middleware to generate trace_id for each request
    
    trace_id = str(uuid4())
    return trace_id


def setup_error_handlers(app: FastAPI):
    """Setup reusable error handlers for the app."""

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        print(f"AppError: {exc}")
        
        if exc.status_code == 422 and isinstance(exc.details, dict) and "fieldErrors" in exc.details:
            payload = ValidationError(
                code=ErrorCode.VALIDATION_FAILED,
                message=exc.message,
                traceId=get_trace_id(request),
                timestamp=datetime.now(UTC),
                path=request.url.path,
                fieldErrors=exc.details.get("fieldErrors", []),
            )
            return JSONResponse(
                content=payload.model_dump(mode="json", by_alias=True, exclude_none=True),
                status_code=422,
            )
            
        payload = ApiError(
            code=exc.code or obtain_code(exc.status_code),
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

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        for error in exc.errors():
            error_type = error.get("type", "")
            message = error.get("msg", "")
            if error_type in {"json_invalid", "value_error.jsondecode"} or "JSON decode" in message:
                payload = ApiError(
                    code=ErrorCode.BAD_REQUEST,
                    message="Invalid JSON",
                    traceId=str(uuid4()),
                    timestamp=datetime.now(UTC),
                    path=request.url.path,
                    details={"hint": "Check for commas and quotes"},
                )
                return JSONResponse(
                    content=payload.model_dump(mode="json", by_alias=True, exclude_none=True),
                    status_code=400,
                )

        field_errors: list[FieldError] = []

        for error in exc.errors():
            loc = error.get("loc", ())
            field_parts = [str(item) for item in loc if item not in {"body", "query", "path"}]
            field = ".".join(field_parts) if field_parts else "body"
            field_errors.append(
                FieldError(
                    field=field,
                    issue=error.get("msg", "something strange happened"),
                    rejectedValue=error.get("input"),
                )
            )

        payload = ValidationError(
            code=ErrorCode.VALIDATION_FAILED,
            message="Validation of some fields failed",
            traceId=str(uuid4()),
            timestamp=datetime.now(UTC),
            path=request.url.path,
            fieldErrors=field_errors,
        )
        return JSONResponse(
            content=payload.model_dump(mode="json", by_alias=True, exclude_none=True),
            status_code=422,
        )
        
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        status_code = exc.status_code
        message = str(exc.detail) if exc.detail else UNKNOWN_ERROR_MESSAGE

        if status_code == 415:
            status_code = 400
            message = "Unsupported Content-Type"
        
        payload = ApiError(
            code=obtain_code(status_code),
            message=message,
            traceId=get_trace_id(request),
            timestamp=datetime.now(UTC),
            path=request.url.path,
            details={"hint": "Check for commas and quotes"},
        )
        return JSONResponse(
            content=payload.model_dump(mode="json", by_alias=True, exclude_none=True),
            status_code=status_code,
        )
        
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
            content=payload.model_dump(mode="json", by_alias=True, exclude_none=True),
            status_code=500,
        )
