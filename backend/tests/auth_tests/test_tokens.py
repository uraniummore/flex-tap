import hashlib
import time
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import jwt as pyjwt

from auth.tokens import (
    AccessClaims,
    InvalidAccessTokenError,
    RefreshTokenMaterial,
    create_access_token,
    create_refresh_token,
    decode_access_token,
    hash_refresh_token,
)
from settings import settings


class AccessTokenTestCase(unittest.TestCase):
    SECRET = "test-secret-with-at-least-thirty-two-chars-of-entropy"
    HS512_SAFE_SECRET = (
        "test-secret-with-at-least-sixty-four-characters-for-hs512-entropy!!"
    )
    ALG = "HS256"
    TTL_MINUTES = 15

    def setUp(self) -> None:
        self._patches = [
            patch.object(settings, "jwt_secret", self.SECRET),
            patch.object(settings, "jwt_alg", self.ALG),
            patch.object(
                settings, "access_token_ttl_minutes", self.TTL_MINUTES
            ),
        ]
        for p in self._patches:
            p.start()

    def tearDown(self) -> None:
        for p in self._patches:
            p.stop()

    def _encode(self, payload: dict, *, secret: str = None, alg: str = None) -> str:
        return pyjwt.encode(
            payload,
            secret or self.SECRET,
            algorithm=alg or self.ALG,
        )

    def test_create_then_decode_roundtrip(self) -> None:
        token = create_access_token(42)

        claims = decode_access_token(token)

        self.assertIsInstance(claims, AccessClaims)
        self.assertEqual(claims.sub, 42)
        self.assertEqual(claims.exp.tzinfo, timezone.utc)
        self.assertEqual(claims.iat.tzinfo, timezone.utc)

    def test_token_expires_after_configured_ttl(self) -> None:
        token = create_access_token(42)

        decoded = pyjwt.decode(token, self.SECRET, algorithms=[self.ALG])

        delta = decoded["exp"] - decoded["iat"]
        self.assertEqual(delta, self.TTL_MINUTES * 60)

    def test_payload_contains_type_claim(self) -> None:
        token = create_access_token(42)

        decoded = pyjwt.decode(token, self.SECRET, algorithms=[self.ALG])

        self.assertEqual(decoded["type"], "access")
        self.assertEqual(decoded["sub"], "42")

    def test_rejects_garbage(self) -> None:
        with self.assertRaises(InvalidAccessTokenError):
            decode_access_token("not.a.real.token")

    def test_rejects_tampered_signature(self) -> None:
        token = create_access_token(42)

        tampered = token[:-4] + ("X" * 4)

        with self.assertRaises(InvalidAccessTokenError):
            decode_access_token(tampered)

    def test_rejects_signed_with_wrong_secret(self) -> None:
        now = int(time.time())
        token = self._encode(
            {
                "sub": "42",
                "iat": now,
                "exp": now + 600,
                "type": "access",
            },
            secret="some-other-secret-also-long-enough",
        )

        with self.assertRaises(InvalidAccessTokenError):
            decode_access_token(token)

    def test_rejects_expired_token(self) -> None:
        now = int(time.time())
        token = self._encode(
            {
                "sub": "42",
                "iat": now - 3600,
                "exp": now - 60,
                "type": "access",
            }
        )

        with self.assertRaises(InvalidAccessTokenError):
            decode_access_token(token)

    def test_rejects_wrong_algorithm(self) -> None:
        now = int(time.time())
        token = self._encode(
            {
                "sub": "42",
                "iat": now,
                "exp": now + 600,
                "type": "access",
            },
            secret=self.HS512_SAFE_SECRET,
            alg="HS512",
        )

        with self.assertRaises(InvalidAccessTokenError):
            decode_access_token(token)

    def test_rejects_wrong_token_type(self) -> None:
        now = int(time.time())
        token = self._encode(
            {
                "sub": "42",
                "iat": now,
                "exp": now + 600,
                "type": "refresh",
            }
        )

        with self.assertRaises(InvalidAccessTokenError):
            decode_access_token(token)

    def test_rejects_missing_type_claim(self) -> None:
        now = int(time.time())
        token = self._encode(
            {
                "sub": "42",
                "iat": now,
                "exp": now + 600,
            }
        )

        with self.assertRaises(InvalidAccessTokenError):
            decode_access_token(token)

    def test_rejects_missing_sub_claim(self) -> None:
        now = int(time.time())
        token = self._encode(
            {
                "iat": now,
                "exp": now + 600,
                "type": "access",
            }
        )

        with self.assertRaises(InvalidAccessTokenError):
            decode_access_token(token)

    def test_rejects_missing_exp_claim(self) -> None:
        now = int(time.time())
        token = self._encode(
            {
                "sub": "42",
                "iat": now,
                "type": "access",
            }
        )

        with self.assertRaises(InvalidAccessTokenError):
            decode_access_token(token)

    def test_rejects_non_integer_sub(self) -> None:
        now = int(time.time())
        token = self._encode(
            {
                "sub": "not-a-number",
                "iat": now,
                "exp": now + 600,
                "type": "access",
            }
        )

        with self.assertRaises(InvalidAccessTokenError):
            decode_access_token(token)


class RefreshTokenTestCase(unittest.TestCase):
    TTL_DAYS = 30

    def setUp(self) -> None:
        self._ttl_patcher = patch.object(
            settings, "refresh_token_ttl_days", self.TTL_DAYS
        )
        self._ttl_patcher.start()

    def tearDown(self) -> None:
        self._ttl_patcher.stop()

    def test_returns_named_tuple_with_three_fields(self) -> None:
        material = create_refresh_token()

        self.assertIsInstance(material, RefreshTokenMaterial)
        self.assertEqual(
            material._fields, ("raw", "token_hash", "expires_at")
        )

    def test_raw_has_high_entropy_length(self) -> None:
        material = create_refresh_token()

        self.assertGreaterEqual(len(material.raw), 40)

    def test_hash_matches_sha256_of_raw(self) -> None:
        material = create_refresh_token()

        expected = hashlib.sha256(material.raw.encode("utf-8")).hexdigest()

        self.assertEqual(material.token_hash, expected)
        self.assertEqual(len(material.token_hash), 64)

    def test_consecutive_calls_produce_distinct_tokens(self) -> None:
        first = create_refresh_token()
        second = create_refresh_token()

        self.assertNotEqual(first.raw, second.raw)
        self.assertNotEqual(first.token_hash, second.token_hash)

    def test_expires_at_is_utc(self) -> None:
        material = create_refresh_token()

        self.assertEqual(material.expires_at.tzinfo, timezone.utc)

    def test_expires_at_matches_configured_ttl(self) -> None:
        before = datetime.now(timezone.utc)
        material = create_refresh_token()
        after = datetime.now(timezone.utc)

        expected_min = before + timedelta(days=self.TTL_DAYS)
        expected_max = after + timedelta(days=self.TTL_DAYS)

        self.assertGreaterEqual(material.expires_at, expected_min)
        self.assertLessEqual(material.expires_at, expected_max)

    def test_hash_refresh_token_is_deterministic(self) -> None:
        raw = "some-known-string"

        self.assertEqual(hash_refresh_token(raw), hash_refresh_token(raw))

    def test_hash_refresh_token_matches_stdlib_sha256(self) -> None:
        raw = "some-known-string"

        self.assertEqual(
            hash_refresh_token(raw),
            hashlib.sha256(raw.encode("utf-8")).hexdigest(),
        )


if __name__ == "__main__":
    unittest.main()
