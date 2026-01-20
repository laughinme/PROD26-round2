from domain.errors import AppError, ErrorCode


class WrongCredentials(AppError):
    status_code = 401
    code = ErrorCode.UNAUTHORIZED
    default_message = "Wrong credentials passed"

class NotAuthenticated(AppError):
    status_code = 401
    code = ErrorCode.UNAUTHORIZED
    default_message = "Not authenticated"

class AlreadyExists(AppError):
    status_code = 409
    code = ErrorCode.EMAIL_ALREADY_EXISTS
    default_message = "This email is already taken"

class UserInactive(AppError):
    status_code = 423
    code = ErrorCode.USER_INACTIVE
    default_message = "User is inactive"
