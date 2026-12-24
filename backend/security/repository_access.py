import re

from fastapi import (
    Depends,
    HTTPException,
    Request
)

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.connection import get_db

from backend.database.models import User

from backend.database.repository_ownership import (
    RepositoryOwnership
)

from backend.security.dependencies import (
    get_current_user
)


def register_repository_owner(
    db: Session,
    repository_id: str,
    user_id
):

    if not re.fullmatch(
        r"repo_[a-f0-9]{32}",
        repository_id
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid repository ID"
        )

    existing = db.get(
        RepositoryOwnership,
        repository_id
    )

    if existing:

        if existing.user_id != user_id:

            raise HTTPException(
                status_code=409,
                detail="Repository ownership conflict"
            )

        return

    ownership = RepositoryOwnership(
        repository_id=repository_id,
        user_id=user_id
    )

    db.add(ownership)
    db.commit()


def get_owned_repository_ids(
    db: Session,
    user_id
):

    return set(
        db.scalars(
            select(
                RepositoryOwnership.repository_id
            ).where(
                RepositoryOwnership.user_id == user_id
            )
        ).all()
    )


def require_repository_access(
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    repository_id = request.path_params.get(
        "repository_id"
    )

    # Listing, upload and GitHub import require
    # authentication but have no repository ID yet.

    if repository_id is None:
        return user

    if not re.fullmatch(
        r"repo_[a-f0-9]{32}",
        repository_id
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid repository ID"
        )

    ownership = db.get(
        RepositoryOwnership,
        repository_id
    )

    if (
        not ownership
        or ownership.user_id != user.id
    ):

        raise HTTPException(
            status_code=404,
            detail="Repository not found"
        )

    return user