import asyncio
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
from functools import wraps
from typing import Any, Awaitable, Callable

import jwt
from aiohttp import web

from app.exceptions import APIError
from app.keys import CONFIG_KEY, USER_ID_KEY


SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1


def _hash_password_sync(
    password: str,
) -> str:
    salt = secrets.token_bytes(16)

    password_hash = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
    )

    return (
        f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}"
        f"${salt.hex()}${password_hash.hex()}"
    )


async def hash_password(
    password: str,
) -> str:
    return await asyncio.to_thread(
        _hash_password_sync,
        password,
    )


def _check_password_sync(
    password: str,
    stored_hash: str,
) -> bool:
    try:
        (
            algorithm,
            n,
            r,
            p,
            salt_hex,
            hash_hex,
        ) = stored_hash.split("$")

        if algorithm != "scrypt":
            return False

        actual_hash = hashlib.scrypt(
            password.encode("utf-8"),
            salt=bytes.fromhex(salt_hex),
            n=int(n),
            r=int(r),
            p=int(p),
        )

        return hmac.compare_digest(
            actual_hash.hex(),
            hash_hex,
        )

    except (TypeError, ValueError):
        return False


async def check_password(
    password: str,
    password_hash: str,
) -> bool:
    return await asyncio.to_thread(
        _check_password_sync,
        password,
        password_hash,
    )


def create_access_token(
    user_id: int,
    secret: str,
    expire_minutes: int,
) -> str:
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(
            minutes=expire_minutes
        ),
    }

    return jwt.encode(
        payload,
        secret,
        algorithm="HS256",
    )


def jwt_required(
    handler: Callable[
        [web.Request],
        Awaitable[web.StreamResponse],
    ],
) -> Callable[
    [web.Request],
    Awaitable[web.StreamResponse],
]:
    @wraps(handler)
    async def wrapper(
        request: web.Request,
    ) -> web.StreamResponse:
        authorization = request.headers.get(
            "Authorization",
            "",
        )

        if not authorization.startswith("Bearer "):
            raise APIError(
                "Не передан JWT-токен",
                status=401,
            )

        token = authorization.removeprefix(
            "Bearer "
        ).strip()

        if not token:
            raise APIError(
                "Не передан JWT-токен",
                status=401,
            )

        config = request.app[CONFIG_KEY]

        try:
            payload: dict[str, Any] = jwt.decode(
                token,
                config.jwt_secret,
                algorithms=["HS256"],
            )

            user_id = int(payload["sub"])

        except jwt.ExpiredSignatureError:
            raise APIError(
                "Срок действия токена истёк",
                status=401,
            )

        except (
            jwt.InvalidTokenError,
            KeyError,
            TypeError,
            ValueError,
        ):
            raise APIError(
                "Некорректный JWT-токен",
                status=401,
            )

        request[USER_ID_KEY] = user_id

        return await handler(request)

    return wrapper