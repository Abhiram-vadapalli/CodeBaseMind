
from sqlalchemy import select, or_

from backend.database.connection import SessionLocal

from backend.database.models import (
    Repository,
    DevelopmentDecision
)


VALID_STATUSES = {
    "proposed",
    "accepted",
    "rejected",
    "superseded",
    "deprecated"
}


VALID_SOURCE_TYPES = {
    "manual",
    "commit",
    "documentation",
    "ai_inferred"
}


STATUS_TRANSITIONS = {
    "proposed": {"accepted", "rejected"},
    "accepted": {"superseded", "deprecated"},
    "rejected": set(),
    "superseded": set(),
    "deprecated": set()
}


def serialize_decision(
    decision: DevelopmentDecision
) -> dict:
    """
    Convert a database decision into a dictionary.
    """

    return {
        "decision_id": decision.id,
        "repository_id": decision.repository_id,
        "title": decision.title,
        "description": decision.description,
        "rationale": decision.rationale,
        "source_type": decision.source_type,
        "source_reference": decision.source_reference,
        "status": decision.status,
        "created_at": decision.created_at.isoformat(),
        "updated_at": decision.updated_at.isoformat()
    }


def create_decision(
    repository_id: str,
    title: str,
    description: str,
    rationale: str | None = None,
    source_type: str = "manual",
    source_reference: str | None = None,
    status: str = "proposed"
) -> dict:
    """
    Record a new development decision.
    """

    title = title.strip()
    description = description.strip()
    source_type = source_type.strip().lower()
    status = status.strip().lower()

    rationale = (
        rationale.strip() or None
        if rationale is not None
        else None
    )

    source_reference = (
        source_reference.strip() or None
        if source_reference is not None
        else None
    )

    if not title:
        raise ValueError("Decision title cannot be empty.")

    if len(title) > 255:
        raise ValueError(
            "Decision title cannot exceed 255 characters."
        )

    if not description:
        raise ValueError(
            "Decision description cannot be empty."
        )

    if len(description) > 10000:
        raise ValueError("Description is too long.")

    if rationale and len(rationale) > 10000:
        raise ValueError("Rationale is too long.")

    if source_reference and len(source_reference) > 2000:
        raise ValueError("Source reference is too long.")

    if source_type not in VALID_SOURCE_TYPES:
        raise ValueError("Invalid decision source type.")

    if status not in VALID_STATUSES:
        raise ValueError("Invalid decision status.")

    if source_type in {"commit", "documentation"}:
        if not source_reference:
            raise ValueError(
                "A supporting source reference is required."
            )

    if source_type == "ai_inferred":
        if status != "proposed":
            raise ValueError(
                "AI-inferred decisions must initially "
                "have proposed status."
            )

    with SessionLocal.begin() as db:

        repository = db.get(
            Repository,
            repository_id
        )

        if repository is None:
            raise FileNotFoundError(
                "Repository memory not found."
            )

        decision = DevelopmentDecision(
            repository_id=repository_id,
            title=title,
            description=description,
            rationale=rationale,
            source_type=source_type,
            source_reference=source_reference,
            status=status
        )

        db.add(decision)

        db.flush()
        db.refresh(decision)

        result = serialize_decision(decision)

    return {
        "status": "success",
        "message": "Development decision recorded.",
        "decision": result
    }


def get_decision(
    repository_id: str,
    decision_id: int
) -> dict:
    """
    Retrieve a specific development decision.
    """

    with SessionLocal() as db:

        decision = db.scalar(
            select(DevelopmentDecision).where(
                DevelopmentDecision.id == decision_id,
                DevelopmentDecision.repository_id
                == repository_id
            )
        )

        if decision is None:
            raise FileNotFoundError(
                "Development decision not found."
            )

        return serialize_decision(decision)


def get_repository_decisions(
    repository_id: str,
    status: str | None = None,
    limit: int = 100
) -> dict:
    """
    Retrieve decisions associated with a repository.
    """

    if not 1 <= limit <= 500:
        raise ValueError(
            "Limit must be between 1 and 500."
        )

    if status is not None:

        status = status.strip().lower()

        if status not in VALID_STATUSES:
            raise ValueError("Invalid decision status.")

    with SessionLocal() as db:

        repository = db.get(
            Repository,
            repository_id
        )

        if repository is None:
            raise FileNotFoundError(
                "Repository memory not found."
            )

        statement = select(
            DevelopmentDecision
        ).where(
            DevelopmentDecision.repository_id
            == repository_id
        )

        if status is not None:

            statement = statement.where(
                DevelopmentDecision.status == status
            )

        statement = statement.order_by(
            DevelopmentDecision.created_at.desc(),
            DevelopmentDecision.id.desc()
        ).limit(limit)

        decisions = db.scalars(statement).all()

        results = [
            serialize_decision(decision)
            for decision in decisions
        ]

        return {
            "repository_id": repository_id,
            "status_filter": status,
            "returned_decisions": len(results),
            "decisions": results
        }


def update_decision_status(
    repository_id: str,
    decision_id: int,
    new_status: str
) -> dict:
    """
    Update the status of an existing decision.
    """

    new_status = new_status.strip().lower()

    if new_status not in VALID_STATUSES:
        raise ValueError("Invalid decision status.")

    with SessionLocal.begin() as db:

        decision = db.scalar(
            select(DevelopmentDecision).where(
                DevelopmentDecision.id == decision_id,
                DevelopmentDecision.repository_id
                == repository_id
            ).with_for_update()
        )

        if decision is None:
            raise FileNotFoundError(
                "Development decision not found."
            )

        previous_status = decision.status

        if new_status != previous_status:

            allowed = STATUS_TRANSITIONS.get(
                previous_status,
                set()
            )

            if new_status not in allowed:
                raise ValueError(
                    f"Cannot change status from "
                    f"{previous_status} to {new_status}."
                )

            decision.status = new_status

            db.flush()
            db.refresh(decision)

        result = serialize_decision(decision)

    return {
        "status": "success",
        "previous_status": previous_status,
        "new_status": new_status,
        "decision": result
    }


def search_decisions(
    repository_id: str,
    query: str,
    limit: int = 20
) -> dict:
    """
    Search decision titles, descriptions and rationale.
    """

    query = query.strip()

    if not query:
        raise ValueError(
            "Search query cannot be empty."
        )

    if len(query) > 500:
        raise ValueError("Search query is too long.")

    if not 1 <= limit <= 100:
        raise ValueError(
            "Limit must be between 1 and 100."
        )

    with SessionLocal() as db:

        repository = db.get(
            Repository,
            repository_id
        )

        if repository is None:
            raise FileNotFoundError(
                "Repository memory not found."
            )

        statement = select(
            DevelopmentDecision
        ).where(

            DevelopmentDecision.repository_id
            == repository_id,

            or_(
                DevelopmentDecision.title.icontains(
                    query,
                    autoescape=True
                ),
                DevelopmentDecision.description.icontains(
                    query,
                    autoescape=True
                ),
                DevelopmentDecision.rationale.icontains(
                    query,
                    autoescape=True
                )
            )

        ).order_by(
            DevelopmentDecision.created_at.desc(),
            DevelopmentDecision.id.desc()
        ).limit(limit)

        decisions = db.scalars(statement).all()

        results = [
            serialize_decision(decision)
            for decision in decisions
        ]

        return {
            "repository_id": repository_id,
            "query": query,
            "returned_decisions": len(results),
            "decisions": results
        }
