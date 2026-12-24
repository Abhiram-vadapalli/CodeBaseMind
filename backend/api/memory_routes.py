
import logging
import re

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.exc import SQLAlchemyError

from backend.services.git_history_service import (
    clone_github_history
)

from backend.services.repository_memory_service import (
    store_repository_history,
    get_repository_history
)

from backend.services.decision_tracker_service import (
    create_decision,
    get_decision,
    get_repository_decisions,
    search_decisions,
    update_decision_status
)

from backend.services.history_analytics_service import (
    analyze_repository_history
)

from backend.services.ai_history_service import (
    generate_repository_history_report
)


# ==========================================
# Router and Logger
# ==========================================

router = APIRouter(
    prefix="/repositories",
    tags=["Repository Memory"]
)

logger = logging.getLogger(__name__)


# ==========================================
# Request Models
# ==========================================

class DevelopmentDecisionRequest(BaseModel):

    title: str = Field(
        min_length=1,
        max_length=255
    )

    description: str = Field(
        min_length=1,
        max_length=10000
    )

    rationale: str | None = Field(
        default=None,
        max_length=10000
    )

    source_type: str = "manual"

    source_reference: str | None = Field(
        default=None,
        max_length=2000
    )

    status: str = "proposed"


class DecisionStatusRequest(BaseModel):

    new_status: str = Field(
        min_length=1,
        max_length=30
    )


class HistoryReportRequest(BaseModel):

    limit: int = Field(
        default=100,
        ge=1,
        le=1000
    )


# ==========================================
# Repository ID Validation
# ==========================================

def validate_repository_id(repository_id: str):

    if not re.fullmatch(
        r"repo_[a-f0-9]{32}",
        repository_id
    ):

        raise HTTPException(
            status_code=400,
            detail="Invalid repository ID."
        )


# ==========================================
# Import GitHub History
# ==========================================

@router.post("/{repository_id}/git-history/import")
def import_git_history(repository_id: str):

    validate_repository_id(repository_id)

    try:

        result = clone_github_history(
            repository_id=repository_id
        )

        return result

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except FileExistsError:

        raise HTTPException(
            status_code=409,
            detail="Git history has already been cloned."
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except HTTPException:

        raise

    except Exception:

        logger.exception(
            "Git history import failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to import Git history."
        )


# ==========================================
# Synchronize Repository Memory
# ==========================================

@router.post("/{repository_id}/memory/sync")
def sync_repository_memory(repository_id: str):

    validate_repository_id(repository_id)

    try:

        result = store_repository_history(
            repository_id=repository_id
        )

        return result

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        logger.exception(
            "Repository memory database sync failed."
        )

        raise HTTPException(
            status_code=503,
            detail="Repository memory database is unavailable."
        )

    except Exception:

        logger.exception(
            "Repository memory synchronization failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to synchronize repository memory."
        )


# ==========================================
# Retrieve Repository History
# ==========================================

@router.get("/{repository_id}/memory/history")
def retrieve_repository_history(

    repository_id: str,

    limit: int = Query(
        default=100,
        ge=1,
        le=1000
    )

):

    validate_repository_id(repository_id)

    try:

        result = get_repository_history(
            repository_id=repository_id,
            limit=limit
        )

        return result

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        logger.exception(
            "Repository history database retrieval failed."
        )

        raise HTTPException(
            status_code=503,
            detail="Repository memory database is unavailable."
        )

    except Exception:

        logger.exception(
            "Repository history retrieval failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve repository history."
        )

# ==========================================
# Create Development Decision
# ==========================================

@router.post(
    "/{repository_id}/memory/decisions",
    status_code=201
)
def create_development_decision(
    repository_id: str,
    request: DevelopmentDecisionRequest
):

    validate_repository_id(repository_id)

    try:

        return create_decision(
            repository_id=repository_id,
            title=request.title,
            description=request.description,
            rationale=request.rationale,
            source_type=request.source_type,
            source_reference=request.source_reference,
            status=request.status
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        logger.exception(
            "Decision creation database error."
        )

        raise HTTPException(
            status_code=503,
            detail="Repository memory database is unavailable."
        )

    except Exception:

        logger.exception(
            "Development decision creation failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to create development decision."
        )


# ==========================================
# Retrieve Repository Decisions
# ==========================================

@router.get("/{repository_id}/memory/decisions")
def retrieve_development_decisions(

    repository_id: str,

    status: str | None = Query(default=None),

    limit: int = Query(
        default=100,
        ge=1,
        le=500
    )

):

    validate_repository_id(repository_id)

    try:

        return get_repository_decisions(
            repository_id=repository_id,
            status=status,
            limit=limit
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        logger.exception(
            "Decision retrieval database error."
        )

        raise HTTPException(
            status_code=503,
            detail="Repository memory database is unavailable."
        )

    except Exception:

        logger.exception(
            "Development decision retrieval failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve development decisions."
        )


# ==========================================
# Search Development Decisions
# ==========================================

@router.get("/{repository_id}/memory/decisions/search")
def search_development_decisions(

    repository_id: str,

    query: str = Query(
        min_length=1,
        max_length=500
    ),

    limit: int = Query(
        default=20,
        ge=1,
        le=100
    )

):

    validate_repository_id(repository_id)

    try:

        return search_decisions(
            repository_id=repository_id,
            query=query,
            limit=limit
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        logger.exception(
            "Decision search database error."
        )

        raise HTTPException(
            status_code=503,
            detail="Repository memory database is unavailable."
        )

    except Exception:

        logger.exception(
            "Development decision search failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to search development decisions."
        )


# ==========================================
# Retrieve Specific Decision
# ==========================================

@router.get(
    "/{repository_id}/memory/decisions/{decision_id}"
)
def retrieve_specific_decision(
    repository_id: str,
    decision_id: int
):

    validate_repository_id(repository_id)

    if decision_id <= 0:

        raise HTTPException(
            status_code=400,
            detail="Invalid decision ID."
        )

    try:

        return get_decision(
            repository_id=repository_id,
            decision_id=decision_id
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        logger.exception(
            "Specific decision database retrieval failed."
        )

        raise HTTPException(
            status_code=503,
            detail="Repository memory database is unavailable."
        )

    except Exception:

        logger.exception(
            "Specific decision retrieval failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve development decision."
        )


# ==========================================
# Update Decision Status
# ==========================================

@router.patch(
    "/{repository_id}/memory/decisions/{decision_id}/status"
)
def update_development_decision_status(

    repository_id: str,

    decision_id: int,

    request: DecisionStatusRequest

):

    validate_repository_id(repository_id)

    if decision_id <= 0:

        raise HTTPException(
            status_code=400,
            detail="Invalid decision ID."
        )

    try:

        return update_decision_status(
            repository_id=repository_id,
            decision_id=decision_id,
            new_status=request.new_status
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        logger.exception(
            "Decision status database update failed."
        )

        raise HTTPException(
            status_code=503,
            detail="Repository memory database is unavailable."
        )

    except Exception:

        logger.exception(
            "Decision status update failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to update decision status."
        )

# ==========================================
# Repository History Analytics
# ==========================================

@router.get("/{repository_id}/memory/analytics")
def retrieve_repository_analytics(

    repository_id: str,

    limit: int = Query(
        default=100,
        ge=1,
        le=1000
    )

):

    validate_repository_id(repository_id)

    try:

        return analyze_repository_history(
            repository_id=repository_id,
            limit=limit
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        logger.exception(
            "Repository analytics database error."
        )

        raise HTTPException(
            status_code=503,
            detail="Repository memory database is unavailable."
        )

    except Exception:

        logger.exception(
            "Repository history analytics failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to analyze repository history."
        )

# ==========================================
# Generate AI Repository History Report
# ==========================================

@router.post("/{repository_id}/memory/report")
def generate_history_report(

    repository_id: str,

    request: HistoryReportRequest

):

    validate_repository_id(repository_id)

    try:

        return generate_repository_history_report(
            repository_id=repository_id,
            limit=request.limit
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        logger.exception(
            "AI history report database error."
        )

        raise HTTPException(
            status_code=503,
            detail="Repository memory database is unavailable."
        )

    except Exception:

        logger.exception(
            "AI repository history report failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to generate AI history report."
        )
