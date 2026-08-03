import json
from typing import Any

from aiohttp import ContentTypeError, web

from app.exceptions import APIError


async def read_json(
    request: web.Request,
) -> dict[str, Any]:
    try:
        data = await request.json()

    except (
        json.JSONDecodeError,
        ContentTypeError,
    ):
        raise APIError(
            "Тело запроса должно содержать корректный JSON",
            status=400,
        )

    if not isinstance(data, dict):
        raise APIError(
            "Тело запроса должно быть JSON-объектом",
            status=400,
        )

    return data