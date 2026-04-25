from typing import List

from sqlalchemy.orm import Session

from db.database_builder import DatabaseBuilder
from db.models import AuthCredential
from db.schemata import AuthCredentialSchema
from db.storage import BaseStorage
from utility.misc_tools import utc_now


class AuthCredentialStorage(BaseStorage):
    def __init__(self, db_builder: DatabaseBuilder = None):
        super().__init__(db_builder)

    def create(
        self,
        schema: AuthCredentialSchema,
        session: Session | None = None,
    ) -> AuthCredentialSchema:
        with self._session(session) as s:
            db_credential = AuthCredential(
                id=schema.id,
                user_id=schema.user_id,
                provider=schema.provider,
                subject=schema.subject,
            )
            s.add(db_credential)
            s.flush()
            s.refresh(db_credential)
            return self._db_to_schema(db_credential)

    def get(
        self, id: int, session: Session | None = None
    ) -> AuthCredentialSchema | None:
        with self._session(session) as s:
            return self._db_to_schema(s.get(AuthCredential, id))

    def get_all(
        self, session: Session | None = None
    ) -> List[AuthCredentialSchema]:
        with self._session(session) as s:
            rows = s.query(AuthCredential).all()
            return [self._db_to_schema(row) for row in rows]

    def get_by_provider_subject(
        self,
        provider: str,
        subject: str,
        session: Session | None = None,
    ) -> AuthCredentialSchema | None:
        with self._session(session) as s:
            row = (
                s.query(AuthCredential)
                .filter(AuthCredential.provider == provider)
                .filter(AuthCredential.subject == subject)
                .first()
            )
            return self._db_to_schema(row)

    def get_by_user_id_provider(
        self,
        user_id: int,
        provider: str,
        session: Session | None = None,
    ) -> AuthCredentialSchema | None:
        with self._session(session) as s:
            row = (
                s.query(AuthCredential)
                .filter(AuthCredential.user_id == user_id)
                .filter(AuthCredential.provider == provider)
                .first()
            )
            return self._db_to_schema(row)

    def update(
        self,
        id: int,
        schema: AuthCredentialSchema,
        session: Session | None = None,
    ) -> AuthCredentialSchema | None:
        with self._session(session) as s:
            row = s.get(AuthCredential, id)
            if row is None:
                return None

            row.provider = schema.provider
            row.subject = schema.subject
            row.updated_at = utc_now()
            s.flush()
            s.refresh(row)
            return self._db_to_schema(row)

    def delete(self, id: int, session: Session | None = None) -> bool:
        with self._session(session) as s:
            row = s.get(AuthCredential, id)
            if row is None:
                return False
            s.delete(row)
            s.flush()
            return True

    def _db_to_schema(
        self, db_model: AuthCredential | None = None
    ) -> AuthCredentialSchema | None:
        if db_model is None:
            return None
        return AuthCredentialSchema.model_validate(db_model)
