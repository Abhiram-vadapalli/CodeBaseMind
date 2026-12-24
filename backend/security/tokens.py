
import hashlib
import secrets
import jwt

from datetime import datetime, timedelta, timezone
from uuid import uuid4

from backend.config import (
    JWT_SECRET_KEY,
    JWT_ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES
)


def utc_now() -> datetime:

    return datetime.now(timezone.utc)


def create_access_token(
    user_id: str,
    session_id: str
) -> str:

    now = utc_now()

    payload = {
        "sub": str(user_id),
        "sid": str(session_id),
        "type": "access",
        "iat": now,
        "exp": now + timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        ),
        "jti": str(uuid4()),
        "iss": "codebasemind",
        "aud": "codebasemind-api"
    }

    return jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )


def decode_access_token(token: str) -> dict:

    payload = jwt.decode(
        token,
        JWT_SECRET_KEY,
        algorithms=[JWT_ALGORITHM],
        issuer="codebasemind",
        audience="codebasemind-api",
        options={
            "require": [
                "sub",
                "sid",
                "type",
                "iat",
                "exp",
                "jti"
            ]
        }
    )

    if payload.get("type") != "access":
        raise jwt.InvalidTokenError(
            "Invalid token type"
        )

    return payload


def generate_secure_token() -> str:

    return secrets.token_urlsafe(48)


def hash_token(token: str) -> str:

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def generate_refresh_token() -> str:

    return generate_secure_token()
