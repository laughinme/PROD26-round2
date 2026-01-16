from fastapi import HTTPException, status

class NotAuthenticated(HTTPException):
    def __init__(self, *args, **kwargs):
        super().__init__(status_code=401, detail='Not authenticated')

class AlreadyExists(HTTPException):
    def __init__(self, *args, **kwargs):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail='This email is already taken'
        )

class Forbidden(HTTPException):
    def __init__(self, *args, **kwargs):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Role or is_active cannot be changed by this user'
        )
