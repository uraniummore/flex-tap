import unittest

from db.database_builder import DatabaseBuilder
from db.schemata import ExerciseSchema, SetSchema, UserSchema, WorkoutSchema
from db.storage.exercise_storage import ExerciseStorage
from db.storage.set_storage import SetStorage
from db.storage.user_storage import UserStorage
from db.storage.workout_storage import WorkoutStorage


class TestUserStorage(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.db_builder = DatabaseBuilder(engine="sqlite:///:memory:")
        cls.db_builder.create_all()
        cls.user_storage = UserStorage(cls.db_builder)

        test_user = UserSchema(
            id=69420,
            username="xX_slayer_Xx",
            is_active=True,
        )
        cls.user_storage.create(test_user)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.db_builder.dispose()

    def tearDown(self):
        self.user_storage.delete(1)

    def test_can_create_user(self):
        user = UserSchema(id=1, username="Test user")
        user = self.user_storage.create(user)

        self.assertEqual(user.id, 1)
        self.assertEqual(user.username, "Test user")
        self.assertTrue(user.is_active)
        self.assertIsNotNone(user.created_at)
        self.assertIsInstance(user, UserSchema)

    def test_can_get_user(self):
        user = self.user_storage.get(69420)

        self.assertEqual(user.id, 69420)
        self.assertEqual(user.username, "xX_slayer_Xx")
        self.assertTrue(user.is_active)
        self.assertIsNotNone(user.created_at)
        self.assertIsInstance(user, UserSchema)

    def test_can_get_all_users(self):
        users = self.user_storage.get_all()

        self.assertEqual(len(users), 1)
        self.assertEqual(users[0].id, 69420)
        self.assertEqual(users[0].username, "xX_slayer_Xx")
        self.assertTrue(users[0].is_active)
        self.assertIsInstance(users[0], UserSchema)

    def test_can_update_user(self):
        user = self.user_storage.get(69420)
        user.username = "No longer a slayer"
        user.is_active = False
        user = self.user_storage.update(69420, user)

        self.assertEqual(user.id, 69420)
        self.assertEqual(user.username, "No longer a slayer")
        self.assertFalse(user.is_active)
        self.assertIsNotNone(user.updated_at)
        self.assertIsInstance(user, UserSchema)

    def test_can_delete_user(self):
        user = UserSchema(id=1, username="Disposable user")
        user = self.user_storage.create(user)

        deleted = self.user_storage.delete(user.id)

        self.assertTrue(deleted)
        user = self.user_storage.get(user.id)
        self.assertIsNone(user)

    def test_delete_user_cascades_to_workouts_exercises_and_sets(self):
        workout_storage = WorkoutStorage(self.db_builder)
        exercise_storage = ExerciseStorage(self.db_builder)
        set_storage = SetStorage(self.db_builder)

        user = self.user_storage.create(UserSchema(id=2, username="Cascade user"))
        workout = workout_storage.create(
            WorkoutSchema(
                id=8001,
                user_id=user.id,
                note="Cascade workout",
            )
        )
        exercise = exercise_storage.create(
            ExerciseSchema(
                id=8002,
                name="Cascade exercise",
                workout_id=workout.id,
            )
        )
        set_entry = set_storage.create(
            SetSchema(
                id=8003,
                reps=5,
                weight=55.0,
                exercise_id=exercise.id,
            )
        )

        deleted = self.user_storage.delete(user.id)

        self.assertTrue(deleted)
        self.assertIsNone(self.user_storage.get(user.id))
        self.assertIsNone(workout_storage.get(workout.id))
        self.assertIsNone(exercise_storage.get(exercise.id))
        self.assertIsNone(set_storage.get(set_entry.id))
