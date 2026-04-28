from typing import Annotated

from fastapi import Header, HTTPException, status

from auth.tokens import InvalidAccessTokenError, decode_access_token
from db.schemata import UserSchema
from db.storage.user_storage import UserStorage
from utility.misc_tools import utc_now


def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
) -> UserSchema:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Unauthorized",
    )

    if not authorization:
        raise unauthorized

    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise unauthorized

    try:
        claims = decode_access_token(token)
    except InvalidAccessTokenError as exc:
        raise unauthorized from exc

    if claims.exp <= utc_now():
        raise unauthorized

    user = UserStorage().get(claims.sub)
    if not user:
        raise unauthorized

    return user
