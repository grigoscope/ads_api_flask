from typing import Any

from aiohttp import web
from sqlalchemy import select

from app.exceptions import APIError
from app.keys import (
    SESSION_FACTORY_KEY,
    USER_ID_KEY,
)
from app.models import Advertisement, User
from app.utils.request_data import read_json
from app.utils.responses import json_response
from app.utils.security import jwt_required


routes = web.RouteTableDef()


def parse_advertisement_id(
    request: web.Request,
) -> int:
    try:
        return int(
            request.match_info["advertisement_id"]
        )

    except (KeyError, ValueError):
        raise APIError(
            "Некорректный идентификатор объявления",
            status=400,
        )


def validate_advertisement_data(
    data: dict[str, Any],
    partial: bool = False,
) -> dict[str, str]:
    allowed_fields = {
        "title",
        "description",
    }

    unknown_fields = set(data) - allowed_fields

    if unknown_fields:
        raise APIError(
            "Неизвестные поля: "
            + ", ".join(
                sorted(unknown_fields)
            )
        )

    if not partial:
        for field in allowed_fields:
            if field not in data:
                raise APIError(
                    f"Не указано поле: {field}"
                )

    if partial and not data:
        raise APIError(
            "Не переданы данные для изменения"
        )

    validated: dict[str, str] = {}

    for field in allowed_fields:
        if field not in data:
            continue

        value = data[field]

        if not isinstance(value, str):
            raise APIError(
                f"Поле {field} должно быть строкой"
            )

        value = value.strip()

        if not value:
            raise APIError(
                f"Поле {field} не должно быть пустым"
            )

        validated[field] = value

    return validated


def advertisement_to_dict(
    advertisement: Advertisement,
    owner_email: str,
) -> dict[str, Any]:
    return {
        "id": advertisement.id,
        "title": advertisement.title,
        "description": advertisement.description,
        "created_at": (
            advertisement.created_at.isoformat()
        ),
        "owner": {
            "id": advertisement.owner_id,
            "email": owner_email,
        },
    }


@routes.get("/ads")
async def get_all_advertisements(
    request: web.Request,
) -> web.Response:
    session_factory = request.app[
        SESSION_FACTORY_KEY
    ]

    async with session_factory() as session:
        result = await session.execute(
            select(
                Advertisement,
                User.email,
            )
            .join(
                User,
                Advertisement.owner_id == User.id,
            )
            .order_by(
                Advertisement.created_at.desc()
            )
        )

        rows = result.all()

    advertisements = [
        advertisement_to_dict(
            advertisement,
            owner_email,
        )
        for advertisement, owner_email in rows
    ]

    return json_response(advertisements)


@routes.get(
    "/ads/{advertisement_id:\\d+}"
)
async def get_advertisement(
    request: web.Request,
) -> web.Response:
    advertisement_id = parse_advertisement_id(
        request
    )

    session_factory = request.app[
        SESSION_FACTORY_KEY
    ]

    async with session_factory() as session:
        result = await session.execute(
            select(
                Advertisement,
                User.email,
            )
            .join(
                User,
                Advertisement.owner_id == User.id,
            )
            .where(
                Advertisement.id == advertisement_id
            )
        )

        row = result.one_or_none()

    if row is None:
        raise APIError(
            "Объявление не найдено",
            status=404,
        )

    advertisement, owner_email = row

    return json_response(
        advertisement_to_dict(
            advertisement,
            owner_email,
        )
    )


@routes.post("/ads")
@jwt_required
async def create_advertisement(
    request: web.Request,
) -> web.Response:
    request_data = await read_json(request)

    data = validate_advertisement_data(
        request_data
    )

    current_user_id = request[USER_ID_KEY]

    session_factory = request.app[
        SESSION_FACTORY_KEY
    ]

    async with session_factory() as session:
        user = await session.get(
            User,
            current_user_id,
        )

        if user is None:
            raise APIError(
                "Пользователь не найден",
                status=401,
            )

        advertisement = Advertisement(
            title=data["title"],
            description=data["description"],
            owner_id=user.id,
        )

        session.add(advertisement)

        await session.commit()
        await session.refresh(advertisement)

    return json_response(
        {
            "message": "Объявление создано",
            "advertisement": advertisement_to_dict(
                advertisement,
                user.email,
            ),
        },
        status=201,
    )


@routes.patch(
    "/ads/{advertisement_id:\\d+}"
)
@routes.put(
    "/ads/{advertisement_id:\\d+}"
)
@jwt_required
async def update_advertisement(
    request: web.Request,
) -> web.Response:
    advertisement_id = parse_advertisement_id(
        request
    )

    current_user_id = request[USER_ID_KEY]

    request_data = await read_json(request)

    data = validate_advertisement_data(
        request_data,
        partial=True,
    )

    session_factory = request.app[
        SESSION_FACTORY_KEY
    ]

    async with session_factory() as session:
        advertisement = await session.get(
            Advertisement,
            advertisement_id,
        )

        if advertisement is None:
            raise APIError(
                "Объявление не найдено",
                status=404,
            )

        if (
            advertisement.owner_id
            != current_user_id
        ):
            raise APIError(
                "Редактировать объявление может только владелец",
                status=403,
            )

        if "title" in data:
            advertisement.title = data["title"]

        if "description" in data:
            advertisement.description = data[
                "description"
            ]

        owner_email = await session.scalar(
            select(User.email).where(
                User.id == current_user_id
            )
        )

        await session.commit()

    return json_response(
        {
            "message": "Объявление изменено",
            "advertisement": advertisement_to_dict(
                advertisement,
                owner_email or "",
            ),
        }
    )


@routes.delete(
    "/ads/{advertisement_id:\\d+}"
)
@jwt_required
async def delete_advertisement(
    request: web.Request,
) -> web.Response:
    advertisement_id = parse_advertisement_id(
        request
    )

    current_user_id = request[USER_ID_KEY]

    session_factory = request.app[
        SESSION_FACTORY_KEY
    ]

    async with session_factory() as session:
        advertisement = await session.get(
            Advertisement,
            advertisement_id,
        )

        if advertisement is None:
            raise APIError(
                "Объявление не найдено",
                status=404,
            )

        if (
            advertisement.owner_id
            != current_user_id
        ):
            raise APIError(
                "Удалять объявление может только владелец",
                status=403,
            )

        await session.delete(advertisement)
        await session.commit()

    return json_response(
        {
            "message": "Объявление удалено",
        }
    )