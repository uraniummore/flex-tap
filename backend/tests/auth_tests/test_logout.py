import unittest
from pathlib import Path
from tempfile import NamedTemporaryFile
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from auth.tokens import create_refresh_token
from db.database_builder import DatabaseBuilder
from db.models import RefreshToken, User
from db.schemata import RefreshTokenSchema, UserSchema
from db.storage.refresh_token_storage import RefreshTokenStorage
from db.storage.user_storage import UserStorage
from routers.auth import router as auth_router


class LogoutRouteTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        tmp = NamedTemporaryFile(prefix="logout_route_", suffix=".db", delete=False)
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
            s.query(User).delete()
            s.commit()

        self.user = UserStorage(self.db_builder).create(UserSchema(username="logout-user"))
        self.refresh_storage = RefreshTokenStorage(self.db_builder)

    def test_logout_with_valid_cookie_revokes_row_and_clears_cookie(self) -> None:
        token = create_refresh_token()
        row = self.refresh_storage.create(
            RefreshTokenSchema(
                user_id=self.user.id,
                token_hash=token.token_hash,
                expires_at=token.expires_at,
            )
        )

        self.client.cookies.set("refresh_token", token.raw)
        response = self.client.post("/auth/logout")

        self.assertEqual(response.status_code, 204)
        set_cookie = response.headers.get("set-cookie", "")
        self.assertIn("refresh_token=", set_cookie)
        self.assertIn("Max-Age=0", set_cookie)

        updated = self.refresh_storage.get(row.id)
        self.assertIsNotNone(updated.revoked_at)

    def test_logout_without_cookie_returns_204_and_no_db_change(self) -> None:
        with self.db_builder.get_session() as s:
            before = s.query(RefreshToken).count()

        response = self.client.post("/auth/logout")
        self.assertEqual(response.status_code, 204)

        with self.db_builder.get_session() as s:
            after = s.query(RefreshToken).count()
        self.assertEqual(after, before)


if __name__ == "__main__":
    unittest.main()
