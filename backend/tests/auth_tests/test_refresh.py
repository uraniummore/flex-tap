import unittest
from datetime import timedelta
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
from utility.misc_tools import utc_now


class RefreshRouteTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        tmp = NamedTemporaryFile(prefix="refresh_route_", suffix=".db", delete=False)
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

        self.user = UserStorage(self.db_builder).create(UserSchema(username="refresh-user"))
        self.refresh_storage = RefreshTokenStorage(self.db_builder)

    def test_refresh_happy_path_rotates_token(self) -> None:
        original = create_refresh_token()
        original_row = self.refresh_storage.create(
            RefreshTokenSchema(
                user_id=self.user.id,
                token_hash=original.token_hash,
                expires_at=original.expires_at,
            )
        )

        self.client.cookies.set("refresh_token", original.raw)
        response = self.client.post(
            "/auth/refresh",
            headers={"User-Agent": "rotate-agent"},
        )

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertIn("access_token", body)
        self.assertEqual(body["token_type"], "bearer")
        self.assertIn("refresh_token=", response.headers.get("set-cookie", ""))

        updated_original = self.refresh_storage.get(original_row.id)
        self.assertIsNotNone(updated_original.revoked_at)

        with self.db_builder.get_session() as s:
            rows = s.query(RefreshToken).all()
            self.assertEqual(len(rows), 2)
            hashes = {row.token_hash for row in rows}
            self.assertIn(original.token_hash, hashes)

    def test_refresh_missing_cookie_returns_401(self) -> None:
        response = self.client.post("/auth/refresh")
        self.assertEqual(response.status_code, 401)

    def test_refresh_unknown_cookie_hash_returns_401(self) -> None:
        self.client.cookies.set("refresh_token", "not-in-db")
        response = self.client.post("/auth/refresh")
        self.assertEqual(response.status_code, 401)

    def test_refresh_revoked_row_returns_401(self) -> None:
        token = create_refresh_token()
        self.refresh_storage.create(
            RefreshTokenSchema(
                user_id=self.user.id,
                token_hash=token.token_hash,
                expires_at=token.expires_at,
                revoked_at=utc_now(),
            )
        )

        self.client.cookies.set("refresh_token", token.raw)
        response = self.client.post("/auth/refresh")
        self.assertEqual(response.status_code, 401)

    def test_refresh_expired_row_returns_401(self) -> None:
        token = create_refresh_token()
        self.refresh_storage.create(
            RefreshTokenSchema(
                user_id=self.user.id,
                token_hash=token.token_hash,
                expires_at=utc_now() - timedelta(minutes=1),
            )
        )

        self.client.cookies.set("refresh_token", token.raw)
        response = self.client.post("/auth/refresh")
        self.assertEqual(response.status_code, 401)


if __name__ == "__main__":
    unittest.main()
