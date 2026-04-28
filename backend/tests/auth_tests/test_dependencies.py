import unittest
from datetime import timedelta
from unittest.mock import patch

from fastapi import HTTPException, status

from auth.dependencies import get_current_user
from auth.tokens import AccessClaims, create_access_token
from db.schemata import UserSchema
from utility.misc_tools import utc_now


class GetCurrentUserDependencyTestCase(unittest.TestCase):
    def test_returns_user_for_valid_bearer_token(self) -> None:
        token = create_access_token(42)
        expected_user = UserSchema(id=42, username="forty-two")

        with patch("auth.dependencies.UserStorage") as storage_cls:
            storage = storage_cls.return_value
            storage.get.return_value = expected_user

            current_user = get_current_user(f"Bearer {token}")

        storage.get.assert_called_once_with(42)
        self.assertEqual(current_user, expected_user)

    def test_raises_401_when_authorization_header_missing(self) -> None:
        with self.assertRaises(HTTPException) as ctx:
            get_current_user(None)

        self.assertEqual(ctx.exception.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(ctx.exception.detail, "Unauthorized")

    def test_raises_401_for_wrong_auth_scheme(self) -> None:
        token = create_access_token(42)

        with self.assertRaises(HTTPException) as ctx:
            get_current_user(f"Basic {token}")

        self.assertEqual(ctx.exception.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(ctx.exception.detail, "Unauthorized")

    def test_raises_401_for_bearer_without_token(self) -> None:
        with self.assertRaises(HTTPException) as ctx:
            get_current_user("Bearer ")

        self.assertEqual(ctx.exception.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(ctx.exception.detail, "Unauthorized")

    def test_raises_401_for_invalid_token(self) -> None:
        with self.assertRaises(HTTPException) as ctx:
            get_current_user("Bearer not.a.real.token")

        self.assertEqual(ctx.exception.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(ctx.exception.detail, "Unauthorized")

    def test_raises_401_when_user_not_found(self) -> None:
        token = create_access_token(101)

        with patch("auth.dependencies.UserStorage") as storage_cls:
            storage = storage_cls.return_value
            storage.get.return_value = None

            with self.assertRaises(HTTPException) as ctx:
                get_current_user(f"Bearer {token}")

        storage.get.assert_called_once_with(101)
        self.assertEqual(ctx.exception.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(ctx.exception.detail, "Unauthorized")

    def test_raises_401_for_expired_claims_even_if_decode_returns(self) -> None:
        with (
            patch("auth.dependencies.decode_access_token") as decode,
            patch("auth.dependencies.UserStorage") as storage_cls,
        ):
            decode.return_value = AccessClaims(
                sub=1,
                iat=utc_now() - timedelta(minutes=10),
                exp=utc_now() - timedelta(seconds=1),
            )

            with self.assertRaises(HTTPException) as ctx:
                get_current_user("Bearer anything")

        storage_cls.return_value.get.assert_not_called()
        self.assertEqual(ctx.exception.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(ctx.exception.detail, "Unauthorized")


if __name__ == "__main__":
    unittest.main()
