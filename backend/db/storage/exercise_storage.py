from typing import List

from sqlalchemy.orm import Session, joinedload

from db.database_builder import DatabaseBuilder
from db.models import Exercise
from db.schemata import ExerciseSchema
from db.storage import BaseStorage


class ExerciseStorage(BaseStorage):
    def __init__(self, db_builder: DatabaseBuilder = None):
        super().__init__(db_builder)

    def _query_with_children(self, s: Session):
        return s.query(Exercise).options(joinedload(Exercise.sets))

    def create(
        self, schema: ExerciseSchema, session: Session | None = None
    ) -> ExerciseSchema:
        with self._session(session) as s:
            new_exercise = Exercise(
                name=schema.name,
                workout_id=schema.workout_id,
                id=schema.id,
            )
            s.add(new_exercise)
            s.flush()
            s.refresh(new_exercise)
            return self._db_to_schema(new_exercise)

    def get(
        self, id: int, session: Session | None = None
    ) -> ExerciseSchema | None:
        with self._session(session) as s:
            db_exercise = (
                self._query_with_children(s).filter(Exercise.id == id).first()
            )
            return self._db_to_schema(db_exercise)

    def get_all(self, session: Session | None = None) -> List[ExerciseSchema]:
        with self._session(session) as s:
            db_exercises = self._query_with_children(s).all()
            return [self._db_to_schema(db) for db in db_exercises]

    def get_by_workout_id(
        self, workout_id: int, session: Session | None = None
    ) -> List[ExerciseSchema]:
        with self._session(session) as s:
            db_exercises = (
                self._query_with_children(s)
                .filter(Exercise.workout_id == workout_id)
                .all()
            )
            return [self._db_to_schema(db) for db in db_exercises]

    def update(
        self,
        id: int,
        schema: ExerciseSchema,
        session: Session | None = None,
    ) -> ExerciseSchema | None:
        with self._session(session) as s:
            db_exercise = (
                self._query_with_children(s).filter(Exercise.id == id).first()
            )
            if db_exercise is None:
                return None

            db_exercise.name = schema.name
            s.flush()
            return self._db_to_schema(db_exercise)

    def delete(self, id: int, session: Session | None = None) -> bool:
        with self._session(session) as s:
            db_exercise = s.get(Exercise, id)
            if db_exercise is None:
                return False
            s.delete(db_exercise)
            s.flush()
            return True

    def _db_to_schema(
        self, db_exercise: Exercise | None = None
    ) -> ExerciseSchema | None:
        if db_exercise is None:
            return None
        return ExerciseSchema.model_validate(db_exercise)
