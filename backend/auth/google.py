from dataclasses import dataclass
from typing import Callable, Optional

import httpx
from joserfc import jwt
from joserfc.errors import JoseError
from joserfc.jwk import KeySet
from joserfc.jwt import JWTClaimsRegistry

from settings import settings

GOOGLE_JWKS_URL = "https://www.googleapis.com/oauth2/v3/certs"
_CLOCK_SKEW_SECONDS = 30
_ALLOWED_ALGORITHMS = ["RS256"]
_ALLOWED_ISSUERS = ["accounts.google.com", "https://accounts.google.com"]

_jwks_cache: KeySet | None = None


class InvalidGoogleIdTokenError(Exception):
    pass


@dataclass(frozen=True)
class GoogleClaims:
    sub: str
    email: str
    email_verified: bool
    name: Optional[str]


def _default_jwks_fetcher() -> dict:
    response = httpx.get(GOOGLE_JWKS_URL, timeout=10)
    response.raise_for_status()
    return response.json()


def _load_key_set(fetcher: Callable[[], dict], force: bool = False) -> KeySet:
    global _jwks_cache

    if _jwks_cache is None or force:
        _jwks_cache = KeySet.import_key_set(fetcher())

    return _jwks_cache


def _decode_once(id_token: str, key_set: KeySet) -> dict:
    token = jwt.decode(id_token, key_set, algorithms=_ALLOWED_ALGORITHMS)

    registry = JWTClaimsRegistry(
        leeway=_CLOCK_SKEW_SECONDS,
        iss={"essential": True, "values": _ALLOWED_ISSUERS},
        aud={"essential": True, "value": settings.google_client_id},
        exp={"essential": True},
    )
    registry.validate(token.claims)

    return token.claims


def verify_google_id_token(
    id_token: str,
    *,
    jwks_fetcher: Callable[[], dict] = _default_jwks_fetcher,
) -> GoogleClaims:
    try:
        claims = _decode_once(id_token, _load_key_set(jwks_fetcher))
    except (JoseError, KeyError, ValueError):
        try:
            claims = _decode_once(
                id_token,
                _load_key_set(jwks_fetcher, force=True),
            )
        except (JoseError, KeyError, ValueError) as retry_error:
            raise InvalidGoogleIdTokenError(str(retry_error)) from retry_error

    if not claims.get("email_verified", False):
        raise InvalidGoogleIdTokenError("Email not verified")

    return GoogleClaims(
        sub=claims["sub"],
        email=claims.get("email", ""),
        email_verified=True,
        name=claims.get("name"),
    )
