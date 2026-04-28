import unittest
from pathlib import Path
from tempfile import NamedTemporaryFile
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from auth.google import GoogleClaims, InvalidGoogleIdTokenError
from db.database_builder import DatabaseBuilder
from db.models import AuthCredential, RefreshToken, User
from db.schemata import AuthCredentialSchema, UserSchema
from db.storage.auth_credential_storage import AuthCredentialStorage
from db.storage.user_storage import UserStorage
from routers.auth import router as auth_router


class GoogleLoginRouteTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        tmp = NamedTemporaryFile(prefix="google_login_", suffix=".db", delete=False)
        tmp.close()
        cls._db_path = Path(tmp.name)
        cls.db_builder = DatabaseBuilder(engine=f"sqlite:///{cls._db_path}")
        cls.db_builder.create_all()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.db_builder.dispose()
        if cls._db_path.exists():
            cls._db_path.unlink()

    def setUp(self) -> None:
        app = FastAPI()
        app.include_router(auth_router)
        self.client = TestClient(app)

        self.db_patcher = patch("routers.auth.DatabaseBuilder", return_value=self.db_builder)
        self.db_patcher.start()
        self.addCleanup(self.db_patcher.stop)

        with self.db_builder.get_session() as s:
            s.query(RefreshToken).delete()
            s.query(AuthCredential).delete()
            s.query(User).delete()
            s.commit()

    def _counts(self) -> tuple[int, int, int]:
        with self.db_builder.get_session() as s:
            return (
                s.query(User).count(),
                s.query(AuthCredential).count(),
                s.query(RefreshToken).count(),
            )

    def test_google_login_creates_user_credential_and_refresh_for_new_subject(self) -> None:
        before = self._counts()

        with patch("routers.auth.verify_google_id_token") as verify:
            verify.return_value = GoogleClaims(
                sub="google-sub-1",
                email="new@example.com",
                email_verified=True,
                name="New User",
            )
            response = self.client.post(
                "/auth/google",
                json={"id_token": "valid-token"},
                headers={"User-Agent": "test-agent"},
            )

        after = self._counts()
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertIn("access_token", body)
        self.assertEqual(body["token_type"], "bearer")
        self.assertIn("expires_in", body)
        self.assertIn("refresh_token=", response.headers.get("set-cookie", ""))
        self.assertEqual(after[0] - before[0], 1)
        self.assertEqual(after[1] - before[1], 1)
        self.assertEqual(after[2] - before[2], 1)

    def test_google_login_existing_subject_reuses_user_and_credential(self) -> None:
        user = UserStorage(self.db_builder).create(UserSchema(username="Existing user"))
        AuthCredentialStorage(self.db_builder).create(
            AuthCredentialSchema(
                user_id=user.id,
                provider="google",
                subject="google-sub-existing",
            )
        )
        before = self._counts()

        with patch("routers.auth.verify_google_id_token") as verify:
            verify.return_value = GoogleClaims(
                sub="google-sub-existing",
                email="existing@example.com",
                email_verified=True,
                name="Existing user",
            )
            response = self.client.post(
                "/auth/google",
                json={"id_token": "valid-token"},
            )

        after = self._counts()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(after[0] - before[0], 0)
        self.assertEqual(after[1] - before[1], 0)
        self.assertEqual(after[2] - before[2], 1)

    def test_google_login_invalid_token_returns_401_and_no_rows(self) -> None:
        before = self._counts()

        with patch("routers.auth.verify_google_id_token") as verify:
            verify.side_effect = InvalidGoogleIdTokenError("bad token")
            response = self.client.post(
                "/auth/google",
                json={"id_token": "invalid-token"},
            )

        after = self._counts()
        self.assertEqual(response.status_code, 401)
        self.assertEqual(after, before)


if __name__ == "__main__":
    unittest.main()
