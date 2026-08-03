import logging

from aiohttp import web

from app.ads.routes import routes as ads_routes
from app.auth.routes import routes as auth_routes
from app.config import Config, get_config
from app.db import database_context
from app.keys import CONFIG_KEY
from app.middlewares import error_middleware
from app.system_routes import routes as system_routes


logging.basicConfig(level=logging.INFO)


def create_app(
    config: Config | None = None,
) -> web.Application:
    app = web.Application(
        middlewares=[error_middleware]
    )

    app[CONFIG_KEY] = config or get_config()

    # Подключение и закрытие базы данных
    app.cleanup_ctx.append(database_context)

    # Подключение маршрутов
    app.add_routes(system_routes)
    app.add_routes(auth_routes)
    app.add_routes(ads_routes)

    return app