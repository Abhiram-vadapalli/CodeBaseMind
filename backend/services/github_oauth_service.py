import httpx

from authlib.integrations.starlette_client import OAuth
from fastapi import HTTPException

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.config import (
    GITHUB_CLIENT_ID,
    GITHUB_CLIENT_SECRET
)

from backend.database.models import (
    User,
    OAuthAccount
)

from backend.services.auth_service import (
    get_user_by_email,
    create_user_session
)


oauth = OAuth()

oauth.register(
    name="github",
    client_id=GITHUB_CLIENT_ID,
    client_secret=GITHUB_CLIENT_SECRET,
    access_token_url=(
        "https://github.com/login/oauth/access_token"
    ),
    authorize_url=(
        "https://github.com/login/oauth/authorize"
    ),
    api_base_url="https://api.github.com/",
    client_kwargs={
        "scope": "read:user user:email",
        "code_challenge_method": "S256"
    }
)


async def authenticate_github_user(
    db: Session,
    access_token: str
):

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json"
    }

    async with httpx.AsyncClient(
        timeout=15
    ) as client:

        profile_response = await client.get(
            "https://api.github.com/user",
            headers=headers
        )

        emails_response = await client.get(
            "https://api.github.com/user/emails",
            headers=headers
        )

        profile_response.raise_for_status()
        emails_response.raise_for_status()

    profile = profile_response.json()
    emails = emails_response.json()

    verified_email = next(
        (
            item["email"]
            for item in emails
            if item.get("primary")
            and item.get("verified")
        ),
        None
    )

    if not verified_email:

        raise HTTPException(
            status_code=400,
            detail="GitHub verified email is required"
        )

    verified_email = verified_email.strip().lower()

    provider_id = str(profile["id"])

    # Check whether GitHub is already linked

    account = db.scalar(
        select(OAuthAccount).where(
            OAuthAccount.provider == "github",
            OAuthAccount.provider_user_id == provider_id
        )
    )

    if account:

        user = db.get(
            User,
            account.user_id
        )

        if (
            not user
            or not user.is_active
            or not user.email_verified
        ):
            raise HTTPException(
                status_code=403,
                detail="Account unavailable"
            )

        account.provider_username = profile["login"]

    else:

        # Find existing CodebaseMind account

        user = get_user_by_email(
            db,
            verified_email
        )

        if user:

            if not user.is_active:

                raise HTTPException(
                    status_code=403,
                    detail="Account is disabled"
                )

            if not user.email_verified:

                raise HTTPException(
                    status_code=403,
                    detail=(
                        "Please verify your existing "
                        "CodebaseMind account first."
                    )
                )

            # Prevent linking a second GitHub identity

            existing_github = db.scalar(
                select(OAuthAccount).where(
                    OAuthAccount.user_id == user.id,
                    OAuthAccount.provider == "github"
                )
            )

            if existing_github:

                raise HTTPException(
                    status_code=409,
                    detail=(
                        "Another GitHub account is "
                        "already linked to this user."
                    )
                )

            # Preserve existing account and password

            if not user.avatar_url:

                user.avatar_url = profile.get(
                    "avatar_url"
                )

        else:

            # Create account for new GitHub user

            user = User(
                name=(
                    profile.get("name")
                    or profile["login"]
                )[:100],

                email=verified_email,

                avatar_url=profile.get(
                    "avatar_url"
                ),

                password_hash=None,

                email_verified=True,

                is_active=True
            )

            db.add(user)

            try:
                db.flush()
            except IntegrityError:
                db.rollback()

                raise HTTPException(
                    status_code=409,
                    detail="Account conflict. Please try again."
                )

        # Link GitHub to new or existing account

        account = OAuthAccount(
            user_id=user.id,
            provider="github",
            provider_user_id=provider_id,
            provider_username=profile["login"]
        )

        db.add(account)

    # Create authenticated session

    try:

        return create_user_session(
            db,
            user
        )

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Account linking conflict. Please try again."
        )