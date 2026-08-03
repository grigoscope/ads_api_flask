from aiohttp import web
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
)

from app.config import Config


CONFIG_KEY = web.AppKey(
    "config",
    Config,
)

ENGINE_KEY = web.AppKey(
    "engine",
    AsyncEngine,
)

SESSION_FACTORY_KEY = web.AppKey(
    "session_factory",
    async_sessionmaker,
)

USER_ID_KEY = "user_id"