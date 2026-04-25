from typing import List

from sqlalchemy.orm import Session

from db.models import SetModel
from db.schemata import SetSchema
from db.storage import BaseStorage


class SetStorage(BaseStorage):
    def create(
        self, schema: SetSchema, session: Session | None = None
    ) -> SetSchema:
        with self._session(session) as s:
            new_set = SetModel(
                reps=schema.reps,
                weight=schema.weight,
                exercise_id=schema.exercise_id,
                id=schema.id,
            )
            s.add(new_set)
            s.flush()
            s.refresh(new_set)
            return self._db_to_schema(new_set)

    def get(
        self, id: int, session: Session | None = None
    ) -> SetSchema | None:
        with self._session(session) as s:
            return self._db_to_schema(s.get(SetModel, id))

    def get_all(self, session: Session | None = None) -> List[SetSchema]:
        with self._session(session) as s:
            db_sets = s.query(SetModel).all()
            return [self._db_to_schema(db_set) for db_set in db_sets]

    def get_by_exercise_id(
        self, exercise_id: int, session: Session | None = None
    ) -> List[SetSchema]:
        with self._session(session) as s:
            db_sets = (
                s.query(SetModel)
                .filter(SetModel.exercise_id == exercise_id)
                .all()
            )
            return [self._db_to_schema(db_set) for db_set in db_sets]

    def update(
        self,
        id: int,
        schema: SetSchema,
        session: Session | None = None,
    ) -> SetSchema | None:
        with self._session(session) as s:
            db_set = s.get(SetModel, id)
            if db_set is None:
                return None

            db_set.reps = schema.reps
            db_set.weight = schema.weight
            s.flush()
            return self._db_to_schema(db_set)

    def delete(self, id: int, session: Session | None = None) -> bool:
        with self._session(session) as s:
            db_set = s.get(SetModel, id)
            if db_set is None:
                return False
            s.delete(db_set)
            s.flush()
            return True

    def _db_to_schema(
        self, db_set: SetModel | None = None
    ) -> SetSchema | None:
        if db_set is None:
            return None
        return SetSchema.model_validate(db_set)
