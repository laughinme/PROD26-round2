from fastapi import HTTPException, status


class RuleNameAlreadyExists(HTTPException):
    def __init__(self, *args, **kwargs):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail='This rule name is already taken'
        )
