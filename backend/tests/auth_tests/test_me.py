import unittest

from fastapi import FastAPI, HTTPException, status
from fastapi.testclient import TestClient

from auth import get_current_user
from db.schemata import UserSchema
from routers.auth import router as auth_router


class MeRouteTestCase(unittest.TestCase):
    def setUp(self) -> None:
        app = FastAPI()
        app.include_router(auth_router)
        self.app = app
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.app.dependency_overrides = {}

    def test_me_returns_user_when_dependency_succeeds(self) -> None:
        expected_user = UserSchema(id=123, username="me-user")

        def override_current_user() -> UserSchema:
            return expected_user

        self.app.dependency_overrides[get_current_user] = override_current_user

        response = self.client.get("/auth/me")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["id"], expected_user.id)
        self.assertEqual(response.json()["username"], expected_user.username)

    def test_me_returns_401_when_dependency_raises(self) -> None:
        def override_current_user() -> UserSchema:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Unauthorized",
            )

        self.app.dependency_overrides[get_current_user] = override_current_user

        response = self.client.get("/auth/me")
        self.assertEqual(response.status_code, 401)


if __name__ == "__main__":
    unittest.main()
