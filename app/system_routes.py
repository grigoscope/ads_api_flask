from aiohttp import web

from app.utils.responses import json_response


routes = web.RouteTableDef()


@routes.get("/")
async def index(
    request: web.Request,
) -> web.Response:
    return json_response(
        {
            "message": "Ads API на aiohttp",
            "health": "/health",
            "advertisements": "/ads",
        }
    )


@routes.get("/health")
async def health(
    request: web.Request,
) -> web.Response:
    return json_response(
        {
            "status": "ok",
        }
    )