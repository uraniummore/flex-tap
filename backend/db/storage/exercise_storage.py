from typing import List

from db.database_builder import DatabaseBuilder
from db.models import Exercise
from db.schemata import ExerciseSchema
from db.storage import BaseStorage
from db.storage.set_storage import SetStorage


class ExerciseStorage(BaseStorage):
    def __init__(self, db_builder: DatabaseBuilder = None):
        super().__init__(db_builder)
        self.set_storage = SetStorage(db_builder)

    def create(self, schema: ExerciseSchema) -> ExerciseSchema:
        with self.db_builder.get_session() as session:
            new_exercise = Exercise(
                name=schema.name,
                workout_id=schema.workout_id,
                id=schema.id,
            )
            session.add(new_exercise)
            session.commit()
            session.refresh(new_exercise)
            return self._db_to_schema(new_exercise)

    def get(self, id: int) -> ExerciseSchema | None:
        with self.db_builder.get_session() as session:
            db_exercise = session.query(Exercise).filter(Exercise.id == id).first()
            return self._db_to_schema(db_exercise)

    def get_all(self) -> List[ExerciseSchema]:
        with self.db_builder.get_session() as session:
            db_exercises = session.query(Exercise).all()
            return [self._db_to_schema(db_exercise) for db_exercise in db_exercises]

    def get_by_workout_id(self, workout_id: int) -> List[ExerciseSchema]:
        with self.db_builder.get_session() as session:
            db_exercises = (
                session.query(Exercise).filter(Exercise.workout_id == workout_id).all()
            )
            return [self._db_to_schema(db_exercise) for db_exercise in db_exercises]

    def update(self, schema: ExerciseSchema) -> ExerciseSchema:
        with self.db_builder.get_session() as session:
            db_exercise = (
                session.query(Exercise).filter(Exercise.id == schema.id).first()
            )
            db_exercise.name = schema.name
            session.commit()
            session.refresh(db_exercise)
            return self._db_to_schema(db_exercise)

    def delete(self, id: int) -> None:
        with self.db_builder.get_session() as session:
            db_exercise = session.query(Exercise).filter(Exercise.id == id).first()
            if db_exercise:
                session.delete(db_exercise)
                session.commit()

    def _db_to_schema(self, db_exercise: Exercise = None) -> ExerciseSchema | None:
        if not db_exercise:
            return None

        schema = ExerciseSchema(
            id=db_exercise.id,
            name=db_exercise.name,
            workout_id=db_exercise.workout_id,
            sets=self.set_storage.get_by_exercise_id(db_exercise.id),
        )

        return ExerciseSchema.model_validate(schema)
