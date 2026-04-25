import unittest
from datetime import datetime

from db.database_builder import DatabaseBuilder
from db.schemata import ExerciseSchema, WorkoutSchema, SetSchema
from db.schemata import UserSchema
from db.storage.exercise_storage import ExerciseStorage
from db.storage.workout_storage import WorkoutStorage
from db.storage.set_storage import SetStorage
from db.storage.user_storage import UserStorage


class TestExerciseStorage(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.db_builder = DatabaseBuilder(engine="sqlite:///:memory:")
        cls.db_builder.create_all()
        cls.exercise_storage = ExerciseStorage(cls.db_builder)

        workout_storage = WorkoutStorage(cls.db_builder)
        user_storage = UserStorage(cls.db_builder)
        cls.test_user = user_storage.create(UserSchema(id=1, username="Test user"))
        test_workout = WorkoutSchema(
            user_id=cls.test_user.id,
            date=datetime(2026, 1, 1, 12, 0, 0),
            note="Test workout",
        )
        cls.test_workout = workout_storage.create(test_workout)

        test_exercise = ExerciseSchema(
            id=69420,
            name="Have you ever heard the tragedy of Darth Plagueis the wise?",
            workout_id=cls.test_workout.id,
        )
        cls.exercise_storage.create(test_exercise)

        set_storage = SetStorage(cls.db_builder)
        test_set = SetSchema(reps=10, weight=100, exercise_id=test_exercise.id)
        cls.test_set = set_storage.create(test_set)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.db_builder.dispose()

    def tearDown(self):
        self.exercise_storage.delete(1)
        

    def test_can_create_exercise(self):
        exercise = ExerciseSchema(id=1, name="Test exercise", workout_id=self.test_workout.id)
        exercise = self.exercise_storage.create(exercise)

        self.assertEqual(exercise.id, 1)
        self.assertEqual(exercise.name, "Test exercise")
        self.assertEqual(exercise.workout_id, self.test_workout.id)
        self.assertIsInstance(exercise, ExerciseSchema)

    def test_can_get_exercise(self):
        exercise = self.exercise_storage.get(69420)

        self.assertEqual(exercise.id, 69420)
        self.assertEqual(exercise.name, "Have you ever heard the tragedy of Darth Plagueis the wise?")
        self.assertEqual(exercise.workout_id, self.test_workout.id)
        self.assertIsInstance(exercise, ExerciseSchema)
        self.assertIn(self.test_set, exercise.sets)

    def test_can_update_exercise(self):
        exercise = self.exercise_storage.get(69420)

        exercise.name = "It's not a story the Jedi would tell you."
        exercise = self.exercise_storage.update(exercise.id, exercise)

        self.assertEqual(exercise.id, 69420)
        self.assertEqual(exercise.name, "It's not a story the Jedi would tell you.")
        self.assertEqual(exercise.workout_id, self.test_workout.id)
        self.assertIsInstance(exercise, ExerciseSchema)
        self.assertIn(self.test_set, exercise.sets)

    def test_can_delete_exercise(self):
        exercise = ExerciseSchema(id=1, name="Test exercise", workout_id=self.test_workout.id)
        exercise = self.exercise_storage.create(exercise)

        self.exercise_storage.delete(exercise.id)

        exercise = self.exercise_storage.get(exercise.id)
        self.assertIsNone(exercise)

    def test_can_get_exercises_by_workout_id(self):
        exercises = self.exercise_storage.get_by_workout_id(self.test_workout.id)

        self.assertEqual(len(exercises), 1)
        self.assertEqual(exercises[0].id, 69420)
        self.assertEqual(exercises[0].name, "Have you ever heard the tragedy of Darth Plagueis the wise?")
        self.assertEqual(exercises[0].workout_id, self.test_workout.id)
        self.assertIsInstance(exercises[0], ExerciseSchema)
        self.assertIn(self.test_set, exercises[0].sets)
