from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from database.relational_db import get_uow, UserInterface


class LastSeenMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)

        user_id = getattr(request.state, "user_id", None)
        if user_id and 200 <= response.status_code < 300:
            try:
                async for uow in get_uow():
                    user_repo = UserInterface(uow.session)
                    await user_repo.increase_last_seen_at(user_id)
                    await uow.commit()
            except Exception:
                print('last seen middleware failed')

        return response
