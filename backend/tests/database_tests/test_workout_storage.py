import unittest

from db.database_builder import DatabaseBuilder
from db.storage.workout_storage import WorkoutStorage

from datetime import datetime
from db.schemata import WorkoutSchema
from db.schemata import ExerciseSchema
from db.schemata import SetSchema
from db.storage.set_storage import SetStorage
from db.storage.exercise_storage import ExerciseStorage


class TestWorkoutStorage(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.db_builder = DatabaseBuilder(engine="sqlite:///:memory:")
        cls.workout_storage = WorkoutStorage(cls.db_builder)
        cls.test_date = datetime(2026, 1, 1, 12, 0, 0)
        exercise_storage = ExerciseStorage(cls.db_builder)
        set_storage = SetStorage(cls.db_builder)

        test_workout = WorkoutSchema(
            date=cls.test_date, note="Test workout numero uno."
        )
        test_workout = cls.workout_storage.create(test_workout)

        test_exercise = ExerciseSchema(name="Test exercise", workout_id=test_workout.id)
        test_exercise = exercise_storage.create(test_exercise)

        test_set = SetSchema(reps=10, weight=100, exercise_id=test_exercise.id)
        test_set = set_storage.create(test_set)

        cls.test_exercise = exercise_storage.get(test_exercise.id)
        cls.test_set = set_storage.get(test_set.id)

    def test_can_create_workout(self):
        new_workout = WorkoutSchema(id=55, date=self.test_date, note="Test workout")
        created_workout = self.workout_storage.create(new_workout)

        self.assertEqual(created_workout.id, 55)
        self.assertEqual(created_workout.date, self.test_date)
        self.assertEqual(created_workout.note, "Test workout")
        self.assertIsInstance(created_workout, WorkoutSchema)

    def test_can_get_workout(self):
        workout = self.workout_storage.get(1)

        self.assertEqual(workout.id, 1)
        self.assertEqual(workout.date, self.test_date)
        self.assertEqual(workout.note, "Test workout numero uno.")
        self.assertIsInstance(workout, WorkoutSchema)
        self.assertIn(self.test_exercise, workout.exercises)
        self.assertIn(self.test_set, self.test_exercise.sets)

    def test_can_update_workout(self):
        workout = self.workout_storage.get(1)
        updated_date = datetime(2026, 1, 2, 12, 0, 0)
        updated_note = "Workout numero dos."
        workout.note = updated_note
        workout.date = updated_date
        updated_workout = self.workout_storage.update(workout)

        self.assertEqual(updated_workout.id, 1)
        self.assertEqual(updated_workout.date, updated_date)
        self.assertEqual(updated_workout.note, updated_note)
        self.assertIsInstance(updated_workout, WorkoutSchema)
        self.assertIn(self.test_exercise, updated_workout.exercises)
        self.assertIn(self.test_set, self.test_exercise.sets)

    def test_can_delete_workout(self):
        workout = WorkoutSchema(id=66, date=self.test_date, note="Execute order 66.")
        workout = self.workout_storage.create(workout)

        self.workout_storage.delete(workout.id)

        workout = self.workout_storage.get(workout.id)
        self.assertIsNone(workout)
