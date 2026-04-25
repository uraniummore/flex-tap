import time
import unittest
from unittest.mock import patch

from joserfc import jwt
from joserfc.jwk import KeySet, RSAKey

from auth import google
from auth.google import (
    GoogleClaims,
    InvalidGoogleIdTokenError,
    verify_google_id_token,
)
from settings import settings


class GoogleVerifierTestCase(unittest.TestCase):
    KID = "test-key-1"
    CLIENT_ID = "test-client-id.apps.googleusercontent.com"

    @classmethod
    def setUpClass(cls) -> None:
        cls.private_key = RSAKey.generate_key(
            2048, parameters={"kid": cls.KID}, private=True
        )
        cls.public_jwks = {
            "keys": [cls.private_key.as_dict(private=False)],
        }

        cls.other_private_key = RSAKey.generate_key(
            2048, parameters={"kid": cls.KID}, private=True
        )

        cls.stale_public_key = RSAKey.generate_key(
            2048, parameters={"kid": "stale-key"}, private=False
        )

    def setUp(self) -> None:
        google._jwks_cache = None

        self._client_id_patcher = patch.object(
            settings, "google_client_id", self.CLIENT_ID
        )
        self._client_id_patcher.start()

    def tearDown(self) -> None:
        self._client_id_patcher.stop()
        google._jwks_cache = None

    def _fetcher(self) -> dict:
        return self.public_jwks

    def _make_token(
        self,
        *,
        signing_key=None,
        drop: tuple = (),
        **overrides,
    ) -> str:
        now = int(time.time())
        claims = {
            "iss": "https://accounts.google.com",
            "aud": self.CLIENT_ID,
            "sub": "1234567890",
            "email": "dave@example.com",
            "email_verified": True,
            "name": "Dave",
            "iat": now,
            "exp": now + 3600,
        }
        claims.update(overrides)
        for field in drop:
            claims.pop(field, None)

        header = {"alg": "RS256", "kid": self.KID}
        return jwt.encode(header, claims, signing_key or self.private_key)

    def test_accepts_valid_token(self) -> None:
        token = self._make_token()

        claims = verify_google_id_token(token, jwks_fetcher=self._fetcher)

        self.assertIsInstance(claims, GoogleClaims)
        self.assertEqual(claims.sub, "1234567890")
        self.assertEqual(claims.email, "dave@example.com")
        self.assertTrue(claims.email_verified)
        self.assertEqual(claims.name, "Dave")

    def test_accepts_token_with_bare_issuer(self) -> None:
        token = self._make_token(iss="accounts.google.com")

        claims = verify_google_id_token(token, jwks_fetcher=self._fetcher)

        self.assertEqual(claims.sub, "1234567890")

    def test_rejects_wrong_audience(self) -> None:
        token = self._make_token(
            aud="someone-else.apps.googleusercontent.com"
        )

        with self.assertRaises(InvalidGoogleIdTokenError):
            verify_google_id_token(token, jwks_fetcher=self._fetcher)

    def test_rejects_email_not_verified(self) -> None:
        token = self._make_token(email_verified=False)

        with self.assertRaises(InvalidGoogleIdTokenError):
            verify_google_id_token(token, jwks_fetcher=self._fetcher)

    def test_rejects_missing_email_verified_claim(self) -> None:
        token = self._make_token(drop=("email_verified",))

        with self.assertRaises(InvalidGoogleIdTokenError):
            verify_google_id_token(token, jwks_fetcher=self._fetcher)

    def test_rejects_expired_token(self) -> None:
        now = int(time.time())
        token = self._make_token(iat=now - 7200, exp=now - 3600)

        with self.assertRaises(InvalidGoogleIdTokenError):
            verify_google_id_token(token, jwks_fetcher=self._fetcher)

    def test_rejects_wrong_issuer(self) -> None:
        token = self._make_token(iss="accounts.evil.com")

        with self.assertRaises(InvalidGoogleIdTokenError):
            verify_google_id_token(token, jwks_fetcher=self._fetcher)

    def test_rejects_missing_audience(self) -> None:
        token = self._make_token(drop=("aud",))

        with self.assertRaises(InvalidGoogleIdTokenError):
            verify_google_id_token(token, jwks_fetcher=self._fetcher)

    def test_rejects_signature_by_different_key(self) -> None:
        token = self._make_token(signing_key=self.other_private_key)

        with self.assertRaises(InvalidGoogleIdTokenError):
            verify_google_id_token(token, jwks_fetcher=self._fetcher)

    def test_retries_on_stale_cache_and_succeeds(self) -> None:
        google._jwks_cache = KeySet([self.stale_public_key])

        call_count = {"n": 0}

        def fetcher() -> dict:
            call_count["n"] += 1
            return self.public_jwks

        token = self._make_token()

        claims = verify_google_id_token(token, jwks_fetcher=fetcher)

        self.assertEqual(claims.sub, "1234567890")
        self.assertEqual(call_count["n"], 1)

    def test_retries_on_stale_cache_and_still_fails(self) -> None:
        stale_jwks = {"keys": [self.stale_public_key.as_dict()]}

        call_count = {"n": 0}

        def fetcher() -> dict:
            call_count["n"] += 1
            return stale_jwks

        token = self._make_token()

        with self.assertRaises(InvalidGoogleIdTokenError):
            verify_google_id_token(token, jwks_fetcher=fetcher)

        self.assertEqual(call_count["n"], 2)


if __name__ == "__main__":
    unittest.main()
