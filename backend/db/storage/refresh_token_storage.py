from datetime import datetime
from typing import List

from sqlalchemy.orm import Session

from db.database_builder import DatabaseBuilder
from db.models import RefreshToken
from db.schemata import RefreshTokenSchema
from db.storage import BaseStorage
from utility.misc_tools import utc_now


class RefreshTokenStorage(BaseStorage):
    def __init__(self, db_builder: DatabaseBuilder = None):
        super().__init__(db_builder)

    def create(
        self,
        schema: RefreshTokenSchema,
        session: Session | None = None,
    ) -> RefreshTokenSchema:
        with self._session(session) as s:
            row = RefreshToken(
                id=schema.id,
                user_id=schema.user_id,
                token_hash=schema.token_hash,
                expires_at=schema.expires_at,
                revoked_at=schema.revoked_at,
                user_agent=schema.user_agent,
            )
            s.add(row)
            s.flush()
            s.refresh(row)
            return self._db_to_schema(row)

    def get(
        self, id: int, session: Session | None = None
    ) -> RefreshTokenSchema | None:
        with self._session(session) as s:
            return self._db_to_schema(s.get(RefreshToken, id))

    def get_all(
        self, session: Session | None = None
    ) -> List[RefreshTokenSchema]:
        with self._session(session) as s:
            rows = s.query(RefreshToken).all()
            return [self._db_to_schema(row) for row in rows]

    def get_by_token_hash(
        self,
        token_hash: str,
        session: Session | None = None,
    ) -> RefreshTokenSchema | None:
        with self._session(session) as s:
            row = (
                s.query(RefreshToken)
                .filter(RefreshToken.token_hash == token_hash)
                .first()
            )
            return self._db_to_schema(row)

    def get_active_by_token_hash(
        self,
        token_hash: str,
        *,
        now: datetime | None = None,
        session: Session | None = None,
    ) -> RefreshTokenSchema | None:
        with self._session(session) as s:
            effective_now = now or utc_now()
            row = (
                s.query(RefreshToken)
                .filter(RefreshToken.token_hash == token_hash)
                .filter(RefreshToken.revoked_at.is_(None))
                .filter(RefreshToken.expires_at > effective_now)
                .first()
            )
            return self._db_to_schema(row)

    def revoke_by_token_hash(
        self,
        token_hash: str,
        *,
        revoked_at: datetime | None = None,
        session: Session | None = None,
    ) -> bool:
        with self._session(session) as s:
            row = (
                s.query(RefreshToken)
                .filter(RefreshToken.token_hash == token_hash)
                .first()
            )
            if row is None:
                return False
            row.revoked_at = revoked_at or utc_now()
            s.flush()
            return True

    def update(
        self,
        id: int,
        schema: RefreshTokenSchema,
        session: Session | None = None,
    ) -> RefreshTokenSchema | None:
        with self._session(session) as s:
            row = s.get(RefreshToken, id)
            if row is None:
                return None

            row.expires_at = schema.expires_at
            row.revoked_at = schema.revoked_at
            row.user_agent = schema.user_agent
            s.flush()
            s.refresh(row)
            return self._db_to_schema(row)

    def delete(self, id: int, session: Session | None = None) -> bool:
        with self._session(session) as s:
            row = s.get(RefreshToken, id)
            if row is None:
                return False
            s.delete(row)
            s.flush()
            return True

    def _db_to_schema(
        self, db_model: RefreshToken | None = None
    ) -> RefreshTokenSchema | None:
        if db_model is None:
            return None
        return RefreshTokenSchema.model_validate(db_model)
