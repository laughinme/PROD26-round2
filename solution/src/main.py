from fastapi import FastAPI
# from fastapi_limiter import FastAPILimiter
from contextlib import asynccontextmanager
from starlette.middleware.cors import CORSMiddleware

from api import get_api_routers
from api.errors import setup_error_handlers
from core.config import Settings, configure_logging
from core.middlewares import LastSeenMiddleware
from database.redis import get_redis
from database.relational_db import wait_for_db


config = Settings() # pyright: ignore[reportCallIssue]
configure_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    redis = get_redis()
    try:
        await wait_for_db()
        # await FastAPILimiter.init(redis)
        yield
    finally:
        await redis.aclose()


app = FastAPI(
    lifespan=lifespan,
    title='Prodcontest API',
    debug=config.DEBUG_MODE,
    # redirect_slashes=True,
)

# Im a public test hacker
app.add_middleware(LastSeenMiddleware)

# Setup error handlers
setup_error_handlers(app)

# Including routers
app.include_router(get_api_routers())


# Базовая архитектура проекта была взята из моего публичного репозитория шаблона. Просили указывать источники кода, который может вызывать подозрения.
# Я всегда в целом пишу код придерживаясь этой архитектуры.

# Ссылка на репо: https://github.com/laughinme/Web-application-template



# Adding middlewares
# allowed_origins = [
#     "http://localhost:5173",
#     "https://localhost:5173",
# ]

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=allowed_origins,
#     allow_methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS', 'PATCH'],
#     allow_headers=['X-CSRF-Token', 'X-Requested-With', 'Accept', 'Content-Type', 'Authorization', 'X-Client'],
#     allow_credentials=True,
# )
