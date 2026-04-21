from db.models import Base
from db.database_builder import DatabaseBuilder
from pydantic import BaseModel
from typing import List


class BaseStorage:
    def __init__(self, db_builder: DatabaseBuilder = None):
        self.db_builder = db_builder or DatabaseBuilder()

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
