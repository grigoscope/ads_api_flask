import json
from typing import Any

from aiohttp import web


def json_response(
    data: Any,
    status: int = 200,
) -> web.Response:
    return web.json_response(
        data,
        status=status,
        dumps=lambda value: json.dumps(
            value,
            ensure_ascii=False,
        ),
    )