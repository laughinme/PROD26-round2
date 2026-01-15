from enum import StrEnum


class SystemRole(StrEnum):
    USER = "USER"
    ADMIN = "ADMIN"


DEFAULT_ROLE = SystemRole.USER
