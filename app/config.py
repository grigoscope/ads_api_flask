import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Config:
    database_url: str
    jwt_secret: str
    jwt_expire_minutes: int
    host: str
    port: int


def get_config() -> Config:
    return Config(
        database_url=os.getenv(
            "DATABASE_URL",
            "sqlite+aiosqlite:///./data/ads.db",
        ),
        jwt_secret=os.getenv(
            "JWT_SECRET",
            "change-this-secret-key",
        ),
        jwt_expire_minutes=int(
            os.getenv("JWT_EXPIRE_MINUTES", "60")
        ),
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8080")),
    )