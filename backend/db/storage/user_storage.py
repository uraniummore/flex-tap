from typing import List

from db.database_builder import DatabaseBuilder
from db.models import User
from db.schemata import UserSchema
from db.storage import BaseStorage
from utility.misc_tools import utc_now


class UserStorage(BaseStorage):
    def __init__(self, db_builder: DatabaseBuilder = None):
        super().__init__(db_builder)

    def create(self, user: UserSchema) -> UserSchema:
        with self.db_builder.get_session() as session:
            new_user = User(
                username=user.username,
                id=user.id,
            )
            session.add(new_user)
            session.commit()
            session.refresh(new_user)
            return self._db_to_schema(new_user)

    def get(self, id: int) -> UserSchema | None:
        with self.db_builder.get_session() as session:
            db_user = session.query(User).filter(User.id == id).first()
            return self._db_to_schema(db_user)

    def get_all(self) -> List[UserSchema]:
        with self.db_builder.get_session() as session:
            db_users = session.query(User).all()
            return [self._db_to_schema(db_user) for db_user in db_users]

    def update(self, user_id: int, user: UserSchema) -> UserSchema | None:
        with self.db_builder.get_session() as session:
            db_user = session.query(User).filter(User.id == user_id).first()

            if not db_user:
                return None

            db_user.username = user.username
            db_user.updated_at = utc_now()
            db_user.is_active = user.is_active
            session.commit()
            session.refresh(db_user)
            return self._db_to_schema(db_user)
    
    def delete(self, id: int) -> bool:
        with self.db_builder.get_session() as session:
            db_user = session.query(User).filter(User.id == id).first()
            if db_user:
                session.delete(db_user)
                session.commit()
                return True
            else:
                return False

    def _db_to_schema(self, db_user: User = None) -> UserSchema | None:
        if not db_user:
            return None

        schema = UserSchema(
            id=db_user.id,
            username=db_user.username,
            created_at=db_user.created_at,
            updated_at=db_user.updated_at,
            is_active=db_user.is_active,
        )

        return UserSchema.model_validate(schema)
