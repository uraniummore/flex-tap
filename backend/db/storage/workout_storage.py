from datetime import datetime
from typing import List

from db.database_builder import DatabaseBuilder
from db.models import Workout
from db.schemata import WorkoutSchema
from db.storage import BaseStorage
from db.storage.exercise_storage import ExerciseStorage


class WorkoutStorage(BaseStorage):
    def __init__(self, db_builder: DatabaseBuilder = None):
        super().__init__(db_builder)
        self.exercise_storage = ExerciseStorage(self.db_builder)

    def create(self, workout: WorkoutSchema) -> WorkoutSchema:
        with self.db_builder.get_session() as session:
            date = workout.date or datetime.now()
            new_workout = Workout(
                date=date,
                note=workout.note,
                id=workout.id,
                user_id=workout.user_id,
            )
            session.add(new_workout)
            session.commit()
            session.refresh(new_workout)

            return WorkoutSchema.model_validate(new_workout)

    def get(self, id: int) -> WorkoutSchema | None:
        with self.db_builder.get_session() as session:
            db_workout = session.query(Workout).filter(Workout.id == id).first()
            return self._db_to_schema(db_workout)

    def get_all(self) -> List[WorkoutSchema]:
        with self.db_builder.get_session() as session:
            db_workouts = session.query(Workout).all()
            return [self._db_to_schema(db_workout) for db_workout in db_workouts]

    def update(self, workout: WorkoutSchema) -> WorkoutSchema:
        with self.db_builder.get_session() as session:
            db_workout = session.query(Workout).filter(Workout.id == workout.id).first()
            db_workout.date = workout.date
            db_workout.note = workout.note
            session.commit()
            session.refresh(db_workout)
            return self._db_to_schema(db_workout)

    def delete(self, id: int) -> None:
        with self.db_builder.get_session() as session:
            db_workout = session.query(Workout).filter(Workout.id == id).first()
            session.delete(db_workout)
            session.commit()

    def _db_to_schema(self, db_workout: Workout = None) -> WorkoutSchema | None:
        if not db_workout:
            return None

        schema = WorkoutSchema(
            id=db_workout.id,
            user_id=db_workout.user_id,
            date=db_workout.date,
            note=db_workout.note,
            exercises=self.exercise_storage.get_by_workout_id(db_workout.id),
        )

        return WorkoutSchema.model_validate(schema)
