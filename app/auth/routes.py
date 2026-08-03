from aiohttp import web
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.exceptions import APIError
from app.keys import (
    CONFIG_KEY,
    SESSION_FACTORY_KEY,
)
from app.models import User
from app.utils.request_data import read_json
from app.utils.responses import json_response
from app.utils.security import (
    check_password,
    create_access_token,
    hash_password,
)


routes = web.RouteTableDef()


def validate_email(
    email: object,
) -> str:
    if not isinstance(email, str):
        raise APIError(
            "Необходимо указать почту"
        )

    normalized_email = email.strip().lower()

    if not normalized_email:
        raise APIError(
            "Необходимо указать почту"
        )

    if "@" not in normalized_email:
        raise APIError(
            "Указана некорректная почта"
        )

    return normalized_email


def validate_password(
    password: object,
) -> str:
    if not isinstance(password, str):
        raise APIError(
            "Необходимо указать пароль"
        )

    if len(password) < 6:
        raise APIError(
            "Пароль должен содержать минимум 6 символов"
        )

    return password


@routes.post("/auth/register")
async def register(
    request: web.Request,
) -> web.Response:
    data = await read_json(request)

    email = validate_email(
        data.get("email")
    )

    password = validate_password(
        data.get("password")
    )

    session_factory = request.app[
        SESSION_FACTORY_KEY
    ]

    async with session_factory() as session:
        existing_user = await session.scalar(
            select(User).where(
                User.email == email
            )
        )

        if existing_user is not None:
            raise APIError(
                "Пользователь с такой почтой уже существует",
                status=409,
            )

        user = User(
            email=email,
            password_hash=await hash_password(
                password
            ),
        )

        session.add(user)

        try:
            await session.commit()

        except IntegrityError:
            await session.rollback()

            raise APIError(
                "Пользователь с такой почтой уже существует",
                status=409,
            )

        await session.refresh(user)

    return json_response(
        {
            "message": "Пользователь зарегистрирован",
            "user": {
                "id": user.id,
                "email": user.email,
            },
        },
        status=201,
    )


@routes.post("/auth/login")
async def login(
    request: web.Request,
) -> web.Response:
    data = await read_json(request)

    email = validate_email(
        data.get("email")
    )

    password = data.get("password")

    if not isinstance(password, str):
        raise APIError(
            "Необходимо указать почту и пароль"
        )

    session_factory = request.app[
        SESSION_FACTORY_KEY
    ]

    async with session_factory() as session:
        user = await session.scalar(
            select(User).where(
                User.email == email
            )
        )

    if user is None:
        raise APIError(
            "Неверная почта или пароль",
            status=401,
        )

    password_is_correct = await check_password(
        password,
        user.password_hash,
    )

    if not password_is_correct:
        raise APIError(
            "Неверная почта или пароль",
            status=401,
        )

    config = request.app[CONFIG_KEY]

    token = create_access_token(
        user_id=user.id,
        secret=config.jwt_secret,
        expire_minutes=config.jwt_expire_minutes,
    )

    return json_response(
        {
            "message": "Авторизация выполнена",
            "access_token": token,
            "user": {
                "id": user.id,
                "email": user.email,
            },
        }
    )