from typing import Annotated

from fastapi import (
    APIRouter,
    Cookie,
    Depends,
    Header,
    HTTPException,
    Response,
    status,
)
from pydantic import BaseModel

from auth import get_current_user
from auth.google import InvalidGoogleIdTokenError, verify_google_id_token
from auth.tokens import create_access_token, create_refresh_token, hash_refresh_token
from db.database_builder import DatabaseBuilder
from db.schemata import AuthCredentialSchema, RefreshTokenSchema, UserSchema
from db.storage.auth_credential_storage import AuthCredentialStorage
from db.storage.refresh_token_storage import RefreshTokenStorage
from db.storage.user_storage import UserStorage
from settings import settings

router = APIRouter(prefix="/auth", tags=["auth"])

_REFRESH_COOKIE_NAME = "refresh_token"
_GOOGLE_PROVIDER = "google"


class GoogleLoginRequest(BaseModel):
    id_token: str


class AccessTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


def _set_refresh_cookie(response: Response, raw_refresh_token: str) -> None:
    response.set_cookie(
        key=_REFRESH_COOKIE_NAME,
        value=raw_refresh_token,
        httponly=True,
        path="/auth",
        domain=settings.cookie_domain,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        max_age=settings.refresh_token_ttl_days * 24 * 60 * 60,
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        key=_REFRESH_COOKIE_NAME,
        path="/auth",
        domain=settings.cookie_domain,
    )


def _create_access_response(user_id: int) -> AccessTokenResponse:
    return AccessTokenResponse(
        access_token=create_access_token(user_id),
        expires_in=settings.access_token_ttl_minutes * 60,
    )


@router.post("/google", response_model=AccessTokenResponse)
def google_login(
    payload: GoogleLoginRequest,
    response: Response,
    user_agent: Annotated[str | None, Header()] = None,
) -> AccessTokenResponse:
    try:
        claims = verify_google_id_token(payload.id_token)
    except InvalidGoogleIdTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Google ID token",
        ) from exc

    db_builder = DatabaseBuilder()
    user_storage = UserStorage(db_builder)
    credential_storage = AuthCredentialStorage(db_builder)
    refresh_storage = RefreshTokenStorage(db_builder)

    with db_builder.get_session() as session:
        credential = credential_storage.get_by_provider_subject(
            _GOOGLE_PROVIDER, claims.sub, session=session
        )

        if credential is None:
            username = claims.name or claims.email or f"google-{claims.sub}"
            user = user_storage.create(UserSchema(username=username), session=session)
            credential_storage.create(
                AuthCredentialSchema(
                    user_id=user.id,
                    provider=_GOOGLE_PROVIDER,
                    subject=claims.sub,
                ),
                session=session,
            )
        else:
            user = user_storage.get(credential.user_id, session=session)
            if user is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid credential mapping",
                )

        refresh = create_refresh_token()
        refresh_storage.create(
            RefreshTokenSchema(
                user_id=user.id,
                token_hash=refresh.token_hash,
                expires_at=refresh.expires_at,
                user_agent=user_agent,
            ),
            session=session,
        )
        session.commit()

    _set_refresh_cookie(response, refresh.raw)
    return _create_access_response(user.id)


@router.post("/refresh", response_model=AccessTokenResponse)
def refresh_access_token(
    response: Response,
    refresh_token: Annotated[str | None, Cookie()] = None,
    user_agent: Annotated[str | None, Header()] = None,
) -> AccessTokenResponse:
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing refresh token",
        )

    db_builder = DatabaseBuilder()
    refresh_storage = RefreshTokenStorage(db_builder)
    user_storage = UserStorage(db_builder)

    with db_builder.get_session() as session:
        token_hash = hash_refresh_token(refresh_token)
        existing = refresh_storage.get_active_by_token_hash(
            token_hash, session=session
        )
        if existing is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
            )

        user = user_storage.get(existing.user_id, session=session)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
            )

        refresh_storage.revoke_by_token_hash(token_hash, session=session)

        rotated = create_refresh_token()
        refresh_storage.create(
            RefreshTokenSchema(
                user_id=user.id,
                token_hash=rotated.token_hash,
                expires_at=rotated.expires_at,
                user_agent=user_agent,
            ),
            session=session,
        )
        session.commit()

    _set_refresh_cookie(response, rotated.raw)
    return _create_access_response(user.id)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    response: Response,
    refresh_token: Annotated[str | None, Cookie()] = None,
) -> None:
    if refresh_token:
        token_hash = hash_refresh_token(refresh_token)
        db_builder = DatabaseBuilder()
        refresh_storage = RefreshTokenStorage(db_builder)
        with db_builder.get_session() as session:
            refresh_storage.revoke_by_token_hash(token_hash, session=session)
            session.commit()
    _clear_refresh_cookie(response)


@router.get("/me", response_model=UserSchema)
def auth_me(
    current_user: Annotated[UserSchema, Depends(get_current_user)],
) -> UserSchema:
    return current_user
