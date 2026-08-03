from aiohttp import web

from app import create_app
from app.config import get_config


if __name__ == "__main__":
    config = get_config()

    web.run_app(
        create_app(config),
        host=config.host,
        port=config.port,
    )