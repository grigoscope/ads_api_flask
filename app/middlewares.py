import logging

from aiohttp import web
from sqlalchemy.exc import SQLAlchemyError

from app.exceptions import APIError
from app.utils.responses import json_response


logger = logging.getLogger(__name__)


@web.middleware
async def error_middleware(
    request: web.Request,
    handler,
) -> web.StreamResponse:
    try:
        return await handler(request)

    except APIError as error:
        return json_response(
            {
                "error": error.message,
            },
            status=error.status,
        )

    except web.HTTPException as error:
        return json_response(
            {
                "error": error.reason,
            },
            status=error.status,
        )

    except SQLAlchemyError:
        logger.exception("Ошибка базы данных")

        return json_response(
            {
                "error": "Ошибка базы данных",
            },
            status=500,
        )

    except Exception:
        logger.exception("Необработанная ошибка")

        return json_response(
            {
                "error": "Внутренняя ошибка сервера",
            },
            status=500,
        )