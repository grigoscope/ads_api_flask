from collections.abc import AsyncIterator
from pathlib import Path

from aiohttp import web
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.keys import (
    CONFIG_KEY,
    ENGINE_KEY,
    SESSION_FACTORY_KEY,
)
from app.models import Base


async def database_context(
    app: web.Application,
) -> AsyncIterator[None]:
    config = app[CONFIG_KEY]

    if config.database_url.startswith("sqlite"):
        Path("data").mkdir(
            parents=True,
            exist_ok=True,
        )

    engine = create_async_engine(
        config.database_url,
        echo=False,
    )

    session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    app[ENGINE_KEY] = engine
    app[SESSION_FACTORY_KEY] = session_factory

    # Создаём таблицы при запуске
    async with engine.begin() as connection:
        await connection.run_sync(
            Base.metadata.create_all
        )

    yield

    # Закрываем соединения при остановке
    await engine.dispose()