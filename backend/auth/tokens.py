import hashlib
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import NamedTuple

import jwt
from jwt.exceptions import InvalidTokenError

from settings import settings
from utility.misc_tools import utc_now

_ACCESS_TOKEN_TYPE = "access"
_REFRESH_TOKEN_BYTES = 32


class InvalidAccessTokenError(Exception):
    pass


@dataclass(frozen=True)
class AccessClaims:
    sub: int
    exp: datetime
    iat: datetime


class RefreshTokenMaterial(NamedTuple):
    raw: str
    token_hash: str
    expires_at: datetime


def create_access_token(user_id: int) -> str:
    issued_at = utc_now()
    expires_at = issued_at + timedelta(
        minutes=settings.access_token_ttl_minutes
    )
    payload = {
        "sub": str(user_id),
        "iat": issued_at,
        "exp": expires_at,
        "type": _ACCESS_TOKEN_TYPE,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_alg)


def decode_access_token(token: str) -> AccessClaims:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_alg],
            options={"require": ["sub", "exp", "iat", "type"]},
        )
    except InvalidTokenError as exc:
        raise InvalidAccessTokenError(str(exc)) from exc

    if payload.get("type") != _ACCESS_TOKEN_TYPE:
        raise InvalidAccessTokenError("Wrong token type")

    try:
        user_id = int(payload["sub"])
    except (TypeError, ValueError) as exc:
        raise InvalidAccessTokenError("Invalid sub claim") from exc

    return AccessClaims(
        sub=user_id,
        exp=datetime.fromtimestamp(payload["exp"], tz=timezone.utc),
        iat=datetime.fromtimestamp(payload["iat"], tz=timezone.utc),
    )


def hash_refresh_token(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def create_refresh_token() -> RefreshTokenMaterial:
    raw = secrets.token_urlsafe(_REFRESH_TOKEN_BYTES)
    expires_at = utc_now() + timedelta(days=settings.refresh_token_ttl_days)
    return RefreshTokenMaterial(
        raw=raw,
        token_hash=hash_refresh_token(raw),
        expires_at=expires_at,
    )
