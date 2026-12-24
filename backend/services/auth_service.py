import logging

from datetime import timedelta

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.database.models import (
    User,
    AuthToken,
    UserSession
)

from backend.security.password import (
    hash_password,
    verify_password,
    needs_rehash
)

from backend.security.tokens import (
    utc_now,
    create_access_token,
    generate_secure_token,
    generate_refresh_token,
    hash_token
)

from backend.config import (
    REFRESH_TOKEN_EXPIRE_DAYS,
    EMAIL_VERIFICATION_EXPIRE_HOURS,
    PASSWORD_RESET_EXPIRE_MINUTES
)

from backend.services.email_service import (
    send_verification_email,
    send_password_reset_email
)

from backend.schemas.auth_schemas import UserResponse


logger = logging.getLogger(__name__)

DUMMY_PASSWORD_HASH = hash_password(
    generate_secure_token()
)


def get_user_by_email(db: Session, email: str):

    return db.scalar(
        select(User).where(
            User.email == email.strip().lower()
        )
    )


def create_auth_token(
    db: Session,
    user_id: str,
    purpose: str,
    expires_in: timedelta
):

    now = utc_now()

    db.execute(
        update(AuthToken)
        .where(
            AuthToken.user_id == user_id,
            AuthToken.purpose == purpose,
            AuthToken.used_at.is_(None)
        )
        .values(used_at=now)
    )

    raw_token = generate_secure_token()

    token = AuthToken(
        user_id=user_id,
        token_hash=hash_token(raw_token),
        purpose=purpose,
        expires_at=now + expires_in
    )

    db.add(token)

    return raw_token


def consume_auth_token(
    db: Session,
    raw_token: str,
    purpose: str
):

    token = db.scalar(
        select(AuthToken)
        .where(
            AuthToken.token_hash == hash_token(raw_token),
            AuthToken.purpose == purpose,
            AuthToken.used_at.is_(None),
            AuthToken.expires_at > utc_now()
        )
        .with_for_update()
    )

    if not token:
        raise HTTPException(
            status_code=400,
            detail="Invalid or expired token"
        )

    token.used_at = utc_now()

    return token


def signup_user(
    db: Session,
    name: str,
    email: str,
    password: str
):

    email = email.strip().lower()
    name = name.strip()

    if len(name) < 2:
        raise HTTPException(
            status_code=400,
            detail="Invalid name"
        )

    # Check whether email already exists
    existing_user = get_user_by_email(db, email)

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="This email is already registered."
        )

    user = User(
        name=name,
        email=email,
        password_hash=hash_password(password),
        email_verified=False,
        is_active=True
    )

    try:

        db.add(user)
        db.flush()

        token = create_auth_token(
            db,
            user.id,
            "email_verification",
            timedelta(
                hours=EMAIL_VERIFICATION_EXPIRE_HOURS
            )
        )

        db.commit()

    except IntegrityError:

        db.rollback()

        if get_user_by_email(db, email):
            raise HTTPException(
                status_code=409,
                detail="This email is already registered."
            )

        logger.exception("Account creation failed.")

        raise HTTPException(
            status_code=500,
            detail="Unable to create account."
        )

    try:

        send_verification_email(
            user.email,
            token
        )

    except Exception:

        logger.exception(
            "Verification email delivery failed."
        )

        raise HTTPException(
            status_code=503,
            detail="Account created, but email delivery failed. Please request a new verification link."
        )

    return {
        "message": "Account created successfully. Check your email for the verification link."
    }
def verify_user_email(
    db: Session,
    raw_token: str
):

    token = consume_auth_token(
        db,
        raw_token,
        "email_verification"
    )

    user = db.get(User, token.user_id)

    if not user or not user.is_active:

        raise HTTPException(
            status_code=400,
            detail="Invalid account"
        )

    user.email_verified = True

    db.commit()

    return {
        "message": "Email verified successfully"
    }


def create_user_session(
    db: Session,
    user: User
):

    refresh_token = generate_refresh_token()

    session = UserSession(
        user_id=user.id,
        refresh_token_hash=hash_token(refresh_token),
        expires_at=utc_now() + timedelta(
            days=REFRESH_TOKEN_EXPIRE_DAYS
        ),
        last_used_at=utc_now()
    )

    db.add(session)

    user.last_login_at = utc_now()

    db.flush()

    access_token = create_access_token(
        user.id,
        session.id
    )

    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": UserResponse.model_validate(user)
    }


def login_user(
    db: Session,
    email: str,
    password: str
):

    user = get_user_by_email(db, email)

    stored_hash = (
        user.password_hash
        if user and user.password_hash
        else DUMMY_PASSWORD_HASH
    )

    valid = verify_password(
        password,
        stored_hash
    )

    if not user or not user.password_hash or not valid:

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user.is_active:

        raise HTTPException(
            status_code=403,
            detail="Account is disabled"
        )

    if not user.email_verified:

        raise HTTPException(
            status_code=403,
            detail="Please verify your email first"
        )

    if needs_rehash(user.password_hash):

        user.password_hash = hash_password(password)

    return create_user_session(db, user)


def resend_verification(
    db: Session,
    email: str
):

    user = get_user_by_email(db, email)

    if user and user.is_active and not user.email_verified:

        token = create_auth_token(
            db,
            user.id,
            "email_verification",
            timedelta(
                hours=EMAIL_VERIFICATION_EXPIRE_HOURS
            )
        )

        db.commit()

        try:

            send_verification_email(
                user.email,
                token
            )

        except Exception:

            logger.warning(
                "Verification email delivery failed."
            )

    return {
        "message": "If eligible, a verification email will be sent."
    }


def refresh_user_session(
    db: Session,
    raw_token: str
):

    session = db.scalar(
        select(UserSession)
        .where(
            UserSession.refresh_token_hash
            == hash_token(raw_token),

            UserSession.revoked_at.is_(None),

            UserSession.expires_at > utc_now()
        )
        .with_for_update()
    )

    if not session:

        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session"
        )

    user = db.get(User, session.user_id)

    if not user or not user.is_active or not user.email_verified:

        raise HTTPException(
            status_code=401,
            detail="Invalid account"
        )

    new_refresh_token = generate_refresh_token()

    session.refresh_token_hash = hash_token(
        new_refresh_token
    )

    session.last_used_at = utc_now()

    access_token = create_access_token(
        user.id,
        session.id
    )

    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
        "user": UserResponse.model_validate(user)
    }


def logout_user(
    db: Session,
    session_id: str,
    user_id: str
):

    db.execute(
        update(UserSession)
        .where(
            UserSession.id == session_id,
            UserSession.user_id == user_id,
            UserSession.revoked_at.is_(None)
        )
        .values(revoked_at=utc_now())
    )

    db.commit()

    return {
        "message": "Logged out successfully"
    }


def forgot_password(
    db: Session,
    email: str
):

    user = get_user_by_email(db, email)

    if user and user.is_active and user.email_verified:

        token = create_auth_token(
            db,
            user.id,
            "password_reset",
            timedelta(
                minutes=PASSWORD_RESET_EXPIRE_MINUTES
            )
        )

        db.commit()

        try:

            send_password_reset_email(
                user.email,
                token
            )

        except Exception:

            logger.warning(
                "Password reset email delivery failed."
            )

    return {
        "message": "If the account exists, a reset link will be sent."
    }


def reset_password(
    db: Session,
    raw_token: str,
    new_password: str
):

    token = consume_auth_token(
        db,
        raw_token,
        "password_reset"
    )

    user = db.get(User, token.user_id)

    if not user or not user.is_active:

        raise HTTPException(
            status_code=400,
            detail="Invalid account"
        )

    user.password_hash = hash_password(
        new_password
    )

    db.execute(
        update(UserSession)
        .where(
            UserSession.user_id == user.id,
            UserSession.revoked_at.is_(None)
        )
        .values(revoked_at=utc_now())
    )

    db.execute(
        update(AuthToken)
        .where(
            AuthToken.user_id == user.id,
            AuthToken.purpose == "password_reset",
            AuthToken.used_at.is_(None)
        )
        .values(used_at=utc_now())
    )

    db.commit()

    return {
        "message": "Password reset successfully"
    }