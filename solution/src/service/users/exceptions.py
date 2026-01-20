from domain.errors import AppError, ErrorCode

class NotAuthenticated(AppError):
    status_code = 401
    code = ErrorCode.UNAUTHORIZED
    default_message = "Not authenticated"

class AlreadyExists(AppError):
    status_code = 409
    code = ErrorCode.EMAIL_ALREADY_EXISTS
    default_message = "This email is already taken"

class Forbidden(AppError):
    status_code = 403
    code = ErrorCode.FORBIDDEN
    default_message = "Role or is_active cannot be changed by this user"
