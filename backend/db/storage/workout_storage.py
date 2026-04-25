from typing import List

from sqlalchemy.orm import Session, joinedload

from db.database_builder import DatabaseBuilder
from db.models import Exercise, Workout
from db.schemata import WorkoutSchema
from db.storage import BaseStorage
from utility.misc_tools import utc_now


class WorkoutStorage(BaseStorage):
    def __init__(self, db_builder: DatabaseBuilder = None):
        super().__init__(db_builder)

    def _query_with_children(self, s: Session):
        return s.query(Workout).options(
            joinedload(Workout.exercises).joinedload(Exercise.sets)
        )

    def create(
        self, workout: WorkoutSchema, session: Session | None = None
    ) -> WorkoutSchema:
        with self._session(session) as s:
            new_workout = Workout(
                date=workout.date or utc_now(),
                note=workout.note,
                id=workout.id,
                user_id=workout.user_id,
            )
            s.add(new_workout)
            s.flush()
            s.refresh(new_workout)
            return self._db_to_schema(new_workout)

    def get(
        self, id: int, session: Session | None = None
    ) -> WorkoutSchema | None:
        with self._session(session) as s:
            db_workout = (
                self._query_with_children(s).filter(Workout.id == id).first()
            )
            return self._db_to_schema(db_workout)

    def get_all(self, session: Session | None = None) -> List[WorkoutSchema]:
        with self._session(session) as s:
            db_workouts = self._query_with_children(s).all()
            return [self._db_to_schema(db_workout) for db_workout in db_workouts]

    def update(
        self,
        id: int,
        workout: WorkoutSchema,
        session: Session | None = None,
    ) -> WorkoutSchema | None:
        with self._session(session) as s:
            db_workout = (
                self._query_with_children(s).filter(Workout.id == id).first()
            )
            if db_workout is None:
                return None

            db_workout.date = workout.date
            db_workout.note = workout.note
            s.flush()
            return self._db_to_schema(db_workout)

    def delete(self, id: int, session: Session | None = None) -> bool:
        with self._session(session) as s:
            db_workout = s.get(Workout, id)
            if db_workout is None:
                return False
            s.delete(db_workout)
            s.flush()
            return True

    def _db_to_schema(
        self, db_workout: Workout | None = None
    ) -> WorkoutSchema | None:
        if db_workout is None:
            return None
        return WorkoutSchema.model_validate(db_workout)
