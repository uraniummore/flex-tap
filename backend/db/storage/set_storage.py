from db.models import SetModel
from db.schemata import SetSchema
from db.storage import BaseStorage
from typing import List


class SetStorage(BaseStorage):
    def create(self, schema: SetSchema) -> SetSchema:
        with self.db_builder.get_session() as session:
            new_set = SetModel(
                reps=schema.reps,
                weight=schema.weight,
                exercise_id=schema.exercise_id,
                id=schema.id,
            )
            session.add(new_set)
            session.commit()
            session.refresh(new_set)

            return self._db_to_schema(new_set)

    def get(self, id: int) -> SetSchema | None:
        with self.db_builder.get_session() as session:
            db_set = session.query(SetModel).filter(SetModel.id == id).first()
            return self._db_to_schema(db_set)

    def get_all(self) -> List[SetSchema]:
        with self.db_builder.get_session() as session:
            db_sets = session.query(SetModel).all()
            return [self._db_to_schema(db_set) for db_set in db_sets]

    def get_by_exercise_id(self, exercise_id: int) -> List[SetSchema]:
        with self.db_builder.get_session() as session:
            db_sets = (
                session.query(SetModel)
                .filter(SetModel.exercise_id == exercise_id)
                .all()
            )
            return [self._db_to_schema(db_set) for db_set in db_sets]

    def update(self, schema: SetSchema) -> SetSchema:
        with self.db_builder.get_session() as session:
            db_set = session.query(SetModel).filter(SetModel.id == schema.id).first()
            db_set.reps = schema.reps
            db_set.weight = schema.weight
            session.commit()
            session.refresh(db_set)
            return self._db_to_schema(db_set)

    def delete(self, id: int) -> None:
        with self.db_builder.get_session() as session:
            db_set = session.query(SetModel).filter(SetModel.id == id).first()
            session.delete(db_set)
            session.commit()

    def _db_to_schema(self, db_set: SetModel = None) -> SetSchema | None:
        if not db_set:
            return None

        schema = SetSchema(
            id=db_set.id,
            reps=db_set.reps,
            weight=db_set.weight,
            exercise_id=db_set.exercise_id,
        )

        return SetSchema.model_validate(schema)
