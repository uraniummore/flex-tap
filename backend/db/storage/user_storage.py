from typing import List

from sqlalchemy.orm import Session

from db.database_builder import DatabaseBuilder
from db.models import User
from db.schemata import UserSchema
from db.storage import BaseStorage
from utility.misc_tools import utc_now


class UserStorage(BaseStorage):
    def __init__(self, db_builder: DatabaseBuilder = None):
        super().__init__(db_builder)

    def create(
        self, user: UserSchema, session: Session | None = None
    ) -> UserSchema:
        with self._session(session) as s:
            new_user = User(
                username=user.username,
                id=user.id,
            )
            s.add(new_user)
            s.flush()
            s.refresh(new_user)
            return self._db_to_schema(new_user)

    def get(
        self, id: int, session: Session | None = None
    ) -> UserSchema | None:
        with self._session(session) as s:
            db_user = s.query(User).filter(User.id == id).first()
            return self._db_to_schema(db_user)

    def get_all(self, session: Session | None = None) -> List[UserSchema]:
        with self._session(session) as s:
            db_users = s.query(User).all()
            return [self._db_to_schema(db_user) for db_user in db_users]

    def update(
        self,
        user_id: int,
        user: UserSchema,
        session: Session | None = None,
    ) -> UserSchema | None:
        with self._session(session) as s:
            db_user = s.query(User).filter(User.id == user_id).first()

            if not db_user:
                return None

            db_user.username = user.username
            db_user.updated_at = utc_now()
            db_user.is_active = user.is_active
            s.flush()
            s.refresh(db_user)
            return self._db_to_schema(db_user)

    def delete(self, id: int, session: Session | None = None) -> bool:
        with self._session(session) as s:
            db_user = s.query(User).filter(User.id == id).first()
            if not db_user:
                return False
            s.delete(db_user)
            s.flush()
            return True

    def _db_to_schema(self, db_user: User | None = None) -> UserSchema | None:
        if not db_user:
            return None

        return UserSchema(
            id=db_user.id,
            username=db_user.username,
            created_at=db_user.created_at,
            updated_at=db_user.updated_at,
            is_active=db_user.is_active,
        )
