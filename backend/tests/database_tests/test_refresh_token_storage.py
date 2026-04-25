import unittest
from datetime import timedelta

from db.database_builder import DatabaseBuilder
from db.schemata import RefreshTokenSchema, UserSchema
from db.storage.refresh_token_storage import RefreshTokenStorage
from db.storage.user_storage import UserStorage
from utility.misc_tools import utc_now


class TestRefreshTokenStorage(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.db_builder = DatabaseBuilder(engine="sqlite:///:memory:")
        cls.db_builder.create_all()
        cls.user_storage = UserStorage(cls.db_builder)
        cls.refresh_storage = RefreshTokenStorage(cls.db_builder)
        cls.seed_user = cls.user_storage.create(
            UserSchema(id=1, username="Refresh user")
        )
        cls.refresh_storage.create(
            RefreshTokenSchema(
                id=20,
                user_id=cls.seed_user.id,
                token_hash="seed-hash",
                expires_at=utc_now() + timedelta(days=30),
            )
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.db_builder.dispose()

    def tearDown(self) -> None:
        self.refresh_storage.delete(21)
        self.refresh_storage.delete(22)
        self.refresh_storage.delete(23)

    def test_can_create_refresh_token(self) -> None:
        created = self.refresh_storage.create(
            RefreshTokenSchema(
                id=21,
                user_id=self.seed_user.id,
                token_hash="hash-21",
                expires_at=utc_now() + timedelta(days=30),
                user_agent="pytest-agent",
            )
        )

        self.assertEqual(created.id, 21)
        self.assertEqual(created.token_hash, "hash-21")
        self.assertEqual(created.user_agent, "pytest-agent")
        self.assertIsNone(created.revoked_at)
        self.assertIsNotNone(created.created_at)

    def test_can_get_by_id(self) -> None:
        found = self.refresh_storage.get(20)
        self.assertIsNotNone(found)
        self.assertEqual(found.token_hash, "seed-hash")

    def test_can_get_by_token_hash(self) -> None:
        found = self.refresh_storage.get_by_token_hash("seed-hash")
        self.assertIsNotNone(found)
        self.assertEqual(found.id, 20)

    def test_get_active_by_token_hash_rejects_revoked(self) -> None:
        self.refresh_storage.create(
            RefreshTokenSchema(
                id=22,
                user_id=self.seed_user.id,
                token_hash="revoked-hash",
                expires_at=utc_now() + timedelta(days=1),
                revoked_at=utc_now(),
            )
        )

        active = self.refresh_storage.get_active_by_token_hash("revoked-hash")
        self.assertIsNone(active)

    def test_get_active_by_token_hash_rejects_expired(self) -> None:
        self.refresh_storage.create(
            RefreshTokenSchema(
                id=23,
                user_id=self.seed_user.id,
                token_hash="expired-hash",
                expires_at=utc_now() - timedelta(minutes=1),
            )
        )

        active = self.refresh_storage.get_active_by_token_hash("expired-hash")
        self.assertIsNone(active)

    def test_get_active_by_token_hash_accepts_valid(self) -> None:
        active = self.refresh_storage.get_active_by_token_hash("seed-hash")
        self.assertIsNotNone(active)
        self.assertEqual(active.id, 20)

    def test_can_revoke_by_token_hash(self) -> None:
        self.refresh_storage.create(
            RefreshTokenSchema(
                id=21,
                user_id=self.seed_user.id,
                token_hash="revoke-me",
                expires_at=utc_now() + timedelta(days=1),
            )
        )

        revoked = self.refresh_storage.revoke_by_token_hash("revoke-me")
        row = self.refresh_storage.get_by_token_hash("revoke-me")

        self.assertTrue(revoked)
        self.assertIsNotNone(row)
        self.assertIsNotNone(row.revoked_at)

    def test_revoke_by_token_hash_returns_false_for_missing(self) -> None:
        revoked = self.refresh_storage.revoke_by_token_hash("missing-hash")
        self.assertFalse(revoked)

    def test_can_delete_refresh_token(self) -> None:
        self.refresh_storage.create(
            RefreshTokenSchema(
                id=21,
                user_id=self.seed_user.id,
                token_hash="delete-me",
                expires_at=utc_now() + timedelta(days=1),
            )
        )
        deleted = self.refresh_storage.delete(21)

        self.assertTrue(deleted)
        self.assertIsNone(self.refresh_storage.get(21))


if __name__ == "__main__":
    unittest.main()
