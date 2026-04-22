from contextlib import contextmanager
from typing import List

from pydantic import BaseModel
from sqlalchemy.orm import Session

from db.database_builder import DatabaseBuilder
from db.models import Base


class BaseStorage:
    def __init__(self, db_builder: DatabaseBuilder = None):
        self.db_builder = db_builder or DatabaseBuilder()

    @contextmanager
    def _session(self, session: Session | None = None):
        """Use a provided session without committing, or open a new one and commit on success.

        When `session` is passed in, the caller owns the transaction: this method
        neither commits nor rolls back. When `session` is None, a fresh session is
        opened via the db builder and committed on successful exit; exceptions
        propagate and the underlying context manager handles rollback + close.
        """
        if session is not None:
            yield session
            return
        with self.db_builder.get_session() as owned:
            yield owned
            owned.commit()

    def create(self, schema: BaseModel) -> BaseModel:
        raise NotImplementedError

    def get(self, id: int) -> BaseModel | None:
        raise NotImplementedError

    def get_all(self) -> List[BaseModel]:
        raise NotImplementedError

    def update(self, schema: BaseModel) -> BaseModel:
        raise NotImplementedError

    def delete(self, id: int) -> None:
        raise NotImplementedError

    def _db_to_schema(self, db_model: Base) -> BaseModel:
        raise NotImplementedError
