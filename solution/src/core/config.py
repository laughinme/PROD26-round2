import logging

from pathlib import Path
from pydantic import SecretStr

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR  = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    """
    Project dependencies config
    """
    model_config = SettingsConfigDict(
        env_file=f'{BASE_DIR}/.env',
        extra='ignore'
    )
    
    STAGE: str = 'prod'
    
    @property
    def ECHO_MODE(self) -> bool:
        return self.STAGE == 'dev'
    
    @property
    def DEBUG_MODE(self) -> bool:
        return self.STAGE == 'dev'
    
    # API settings
    API_PORT: int = 8080
    API_HOST: str = '0.0.0.0'
    
    # Security settings    
    RANDOM_SECRET: str
    JWT_ALGO: str = 'HS256'
    ACCESS_TTL: int = 3600
    # REFRESH_TTL: int = 60 * 60 * 24 * 7
    # CSRF_HMAC_KEY: bytes
    
    # Database settings
    ADMIN_EMAIL: str
    ADMIN_FULLNAME: str
    ADMIN_PASSWORD: SecretStr

    DB_HOST: str | None = None
    DB_PORT: int = 5432
    DB_NAME: str | None = None
    DB_USER: str | None = None
    DB_PASSWORD: SecretStr | None = None

    REDIS_HOST: str | None = None
    REDIS_PORT: int = 6379

    DATABASE_URL: str | None = None
    REDIS_URL: str | None = None


    def model_post_init(self, __context) -> None:
        if not self.DATABASE_URL:
            password = self.DB_PASSWORD.get_secret_value() if self.DB_PASSWORD else ""
            self.DATABASE_URL = (
            f"postgresql+asyncpg://{self.DB_USER}:{password}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )
        if not self.REDIS_URL:
            self.REDIS_URL = f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"
    
config = Settings() # pyright: ignore[reportCallIssue]


def configure_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(filename)s:%(lineno)d] %(message)s",
    )
