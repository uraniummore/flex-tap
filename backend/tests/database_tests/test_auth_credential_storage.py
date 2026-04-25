import unittest

from db.database_builder import DatabaseBuilder
from db.schemata import AuthCredentialSchema, UserSchema
from db.storage.auth_credential_storage import AuthCredentialStorage
from db.storage.user_storage import UserStorage


class TestAuthCredentialStorage(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.db_builder = DatabaseBuilder(engine="sqlite:///:memory:")
        cls.db_builder.create_all()
        cls.user_storage = UserStorage(cls.db_builder)
        cls.credential_storage = AuthCredentialStorage(cls.db_builder)
        cls.seed_user = cls.user_storage.create(
            UserSchema(id=1, username="Auth user")
        )
        cls.credential_storage.create(
            AuthCredentialSchema(
                id=10,
                user_id=cls.seed_user.id,
                provider="google",
                subject="sub-seed",
            )
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.db_builder.dispose()

    def tearDown(self) -> None:
        self.credential_storage.delete(11)
        self.credential_storage.delete(12)

    def test_can_create_credential(self) -> None:
        created = self.credential_storage.create(
            AuthCredentialSchema(
                id=11,
                user_id=self.seed_user.id,
                provider="github",
                subject="gh-123",
            )
        )

        self.assertEqual(created.id, 11)
        self.assertEqual(created.user_id, self.seed_user.id)
        self.assertEqual(created.provider, "github")
        self.assertEqual(created.subject, "gh-123")
        self.assertIsNotNone(created.created_at)
        self.assertIsNotNone(created.updated_at)

    def test_can_get_by_id(self) -> None:
        found = self.credential_storage.get(10)

        self.assertIsNotNone(found)
        self.assertEqual(found.provider, "google")
        self.assertEqual(found.subject, "sub-seed")

    def test_can_get_by_provider_subject(self) -> None:
        found = self.credential_storage.get_by_provider_subject(
            "google", "sub-seed"
        )

        self.assertIsNotNone(found)
        self.assertEqual(found.id, 10)
        self.assertEqual(found.user_id, self.seed_user.id)

    def test_get_by_provider_subject_returns_none_for_missing(self) -> None:
        found = self.credential_storage.get_by_provider_subject(
            "google", "missing"
        )
        self.assertIsNone(found)

    def test_can_get_by_user_id_provider(self) -> None:
        found = self.credential_storage.get_by_user_id_provider(
            self.seed_user.id, "google"
        )

        self.assertIsNotNone(found)
        self.assertEqual(found.subject, "sub-seed")

    def test_can_update_credential(self) -> None:
        created = self.credential_storage.create(
            AuthCredentialSchema(
                id=12,
                user_id=self.seed_user.id,
                provider="apple",
                subject="old-subject",
            )
        )
        updated = self.credential_storage.update(
            created.id,
            AuthCredentialSchema(
                id=created.id,
                user_id=created.user_id,
                provider="apple",
                subject="new-subject",
            ),
        )

        self.assertIsNotNone(updated)
        self.assertEqual(updated.subject, "new-subject")
        self.assertGreaterEqual(updated.updated_at, created.updated_at)

    def test_can_delete_credential(self) -> None:
        created = self.credential_storage.create(
            AuthCredentialSchema(
                id=11,
                user_id=self.seed_user.id,
                provider="apple",
                subject="apple-sub",
            )
        )

        deleted = self.credential_storage.delete(created.id)

        self.assertTrue(deleted)
        self.assertIsNone(self.credential_storage.get(created.id))


if __name__ == "__main__":
    unittest.main()
