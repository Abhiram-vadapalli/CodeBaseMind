import jwt

from fastapi import Depends, HTTPException
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from sqlalchemy.orm import Session

from backend.database.connection import get_db

from backend.database.models import (
    User,
    UserSession
)

from backend.security.tokens import (
    decode_access_token,
    utc_now
)


bearer_scheme = HTTPBearer(
    auto_error=False
)


def get_current_auth(
    credentials: HTTPAuthorizationCredentials = Depends(
        bearer_scheme
    ),
    db: Session = Depends(get_db)
):

    unauthorized = HTTPException(
        status_code=401,
        detail="Invalid or expired authentication",
        headers={
            "WWW-Authenticate": "Bearer"
        }
    )

    if not credentials:

        raise unauthorized

    try:

        payload = decode_access_token(
            credentials.credentials
        )

    except jwt.InvalidTokenError:

        raise unauthorized

    user = db.get(
        User,
        payload["sub"]
    )

    session = db.get(
        UserSession,
        payload["sid"]
    )

    if not user or not session:

        raise unauthorized

    if (
        not user.is_active
        or not user.email_verified
        or session.user_id != user.id
        or session.revoked_at is not None
        or session.expires_at <= utc_now()
    ):

        raise unauthorized

    return {
        "user": user,
        "session": session
    }


def get_current_user(
    auth: dict = Depends(get_current_auth)
) -> User:

    return auth["user"]