from domain.errors import AppError, ErrorCode


class RuleNameAlreadyExists(AppError):
    status_code = 409
    code = ErrorCode.RULE_NAME_ALREADY_EXISTS
    default_message = "This rule name is already taken"
