import unittest

from db.database_builder import DatabaseBuilder
from db.storage.workout_storage import WorkoutStorage

from datetime import datetime
from db.schemata import WorkoutSchema
from db.schemata import ExerciseSchema
from db.schemata import SetSchema
from db.schemata import UserSchema
from db.storage.set_storage import SetStorage
from db.storage.exercise_storage import ExerciseStorage
from db.storage.user_storage import UserStorage


class TestWorkoutStorage(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.db_builder = DatabaseBuilder(engine="sqlite:///:memory:")
        cls.db_builder.create_all()
        cls.workout_storage = WorkoutStorage(cls.db_builder)
        cls.test_date = datetime(2026, 1, 1, 12, 0, 0)
        user_storage = UserStorage(cls.db_builder)
        exercise_storage = ExerciseStorage(cls.db_builder)
        set_storage = SetStorage(cls.db_builder)
        cls.test_user = user_storage.create(UserSchema(id=1, username="Test user"))

        test_workout = WorkoutSchema(
            user_id=cls.test_user.id, date=cls.test_date, note="Test workout numero uno."
        )
        test_workout = cls.workout_storage.create(test_workout)

        test_exercise = ExerciseSchema(name="Test exercise", workout_id=test_workout.id)
        test_exercise = exercise_storage.create(test_exercise)

        test_set = SetSchema(reps=10, weight=100, exercise_id=test_exercise.id)
        test_set = set_storage.create(test_set)

        cls.test_exercise = exercise_storage.get(test_exercise.id)
        cls.test_set = set_storage.get(test_set.id)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.db_builder.dispose()

    def test_can_create_workout(self):
        new_workout = WorkoutSchema(
            id=55, user_id=self.test_user.id, date=self.test_date, note="Test workout"
        )
        created_workout = self.workout_storage.create(new_workout)

        self.assertEqual(created_workout.id, 55)
        self.assertEqual(created_workout.user_id, self.test_user.id)
        self.assertEqual(created_workout.date, self.test_date)
        self.assertEqual(created_workout.note, "Test workout")
        self.assertIsInstance(created_workout, WorkoutSchema)

    def test_can_get_workout(self):
        workout = self.workout_storage.get(1)

        self.assertEqual(workout.id, 1)
        self.assertEqual(workout.user_id, self.test_user.id)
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
        updated_workout = self.workout_storage.update(workout.id, workout)

        self.assertEqual(updated_workout.id, 1)
        self.assertEqual(updated_workout.user_id, self.test_user.id)
        self.assertEqual(updated_workout.date, updated_date)
        self.assertEqual(updated_workout.note, updated_note)
        self.assertIsInstance(updated_workout, WorkoutSchema)
        self.assertIn(self.test_exercise, updated_workout.exercises)
        self.assertIn(self.test_set, self.test_exercise.sets)

    def test_can_delete_workout(self):
        workout = WorkoutSchema(
            id=66, user_id=self.test_user.id, date=self.test_date, note="Execute order 66."
        )
        workout = self.workout_storage.create(workout)

        self.workout_storage.delete(workout.id)

        workout = self.workout_storage.get(workout.id)
        self.assertIsNone(workout)

    def test_delete_workout_cascades_to_exercises_and_sets(self):
        exercise_storage = ExerciseStorage(self.db_builder)
        set_storage = SetStorage(self.db_builder)

        workout = self.workout_storage.create(
            WorkoutSchema(
                id=67,
                user_id=self.test_user.id,
                date=self.test_date,
                note="Cascade test workout",
            )
        )
        exercise = exercise_storage.create(
            ExerciseSchema(
                id=6001,
                name="Cascade test exercise",
                workout_id=workout.id,
            )
        )
        set_entry = set_storage.create(
            SetSchema(
                id=7001,
                reps=8,
                weight=42.0,
                exercise_id=exercise.id,
            )
        )

        self.workout_storage.delete(workout.id)

        self.assertIsNone(self.workout_storage.get(workout.id))
        self.assertIsNone(exercise_storage.get(exercise.id))
        self.assertIsNone(set_storage.get(set_entry.id))
