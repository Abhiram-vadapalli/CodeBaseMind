from fastapi import APIRouter, Depends, File, Form, UploadFile, HTTPException

from backend.ingestion.repository_upload import save_uploaded_repository
from backend.ingestion.github_import import import_github_repository
from backend.ingestion.file_loader import load_repository_files
from backend.services.dependency_graph_service import (
    get_saved_dependency_graph
)
from backend.services.indexing_service import process_repository
from backend.services.vector_indexing_service import index_repository
from backend.services.search_service import search_repository
from backend.services.keyword_search_service import search_repository_keywords
from backend.services.hybrid_search_service import hybrid_search_repository
from backend.services.rag_services import generate_rag_answer
from backend.services.dependency_service import (
    analyze_repository_dependencies
)

from backend.services.ai_impact_service import (
    generate_impact_report
)
from backend.services.ai_bug_service import (
    generate_bug_report
)
from pydantic import BaseModel, Field

import logging

from backend.services.repository_management_service import (
    list_repositories,
    get_repository_status
)

from backend.services.repository_deletion_service import (
    delete_repository
)


from sqlalchemy.orm import Session

from backend.database.connection import get_db

from backend.database.models import User

from backend.security.dependencies import (
    get_current_user
)

from backend.security.repository_access import (
    register_repository_owner,
    get_owned_repository_ids
)

logger = logging.getLogger(__name__)

class BugInvestigationRequest(BaseModel):

    error_text: str = Field(
        min_length=1,
        max_length=15000
    )

class ImpactAnalysisRequest(BaseModel):

    target_node: str = Field(
        min_length=1,
        max_length=2000
    )

    proposed_change: str = Field(
        default="",
        max_length=5000
    )
router = APIRouter(
    prefix="/repositories",
    tags=["Repositories"]
)

@router.get("")
def list_repositories_api(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    try:

        allowed_ids = get_owned_repository_ids(
            db,
            user.id
        )

        return list_repositories(
            allowed_repository_ids=allowed_ids
        )

    except Exception:

        logger.exception(
            "Repository listing failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve repositories."
        )

@router.post("/upload")
async def upload_repository(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = await save_uploaded_repository(file)

    register_repository_owner(
        db,
        result["repository_id"],
        user.id
    )

    return {
        "message": "Repository uploaded successfully!",
        "repository": result
    }


@router.post("/import-github")
async def import_github(
    repo_url: str = Form(...),
    branch: str = Form(""),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = await import_github_repository(
        repo_url=repo_url,
        branch=branch
    )

    register_repository_owner(
        db,
        result["repository_id"],
        user.id
    )

    return {
        "message": "GitHub repository imported successfully!",
        "repository": result
    }

@router.get("/{repository_id}/files")
def get_repository_files(repository_id: str):
    try:
        files = load_repository_files(repository_id)

        file_details = [
            {
                "file_path": item["file_path"],
                "language": item["language"],
                "file_size": item["file_size"],
            }
            for item in files
        ]

        return {
            "repository_id": repository_id,
            "total_files": len(files),
            "files": file_details,
        }

    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Repository not found.")

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.post("/{repository_id}/parse")
def parse_repository(repository_id: str):
    try:
        result = process_repository(repository_id)

        return {
            "message": "Repository parsing and chunking completed!",
            "result": result
        }

    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Repository not found.")

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Processing failed: {str(error)}"
        )


@router.post("/{repository_id}/index")
def create_repository_index(repository_id: str):
    try:
        result = index_repository(repository_id)

        return {
            "message": "Repository embeddings generated successfully!",
            "result": result
        }

    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Indexing failed: {str(error)}"
        )


@router.get("/{repository_id}/search")
def search_repository_api(
    repository_id: str,
    query: str,
    top_k: int = 5
):
    try:
        return search_repository(
            repository_id=repository_id,
            query=query,
            top_k=top_k
        )

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(error)}"
        )


@router.get("/{repository_id}/keyword-search")
def keyword_search_api(
    repository_id: str,
    query: str,
    top_k: int = 5
):
    try:
        return search_repository_keywords(
            repository_id=repository_id,
            query=query,
            top_k=top_k
        )

    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Keyword search failed: {str(error)}"
        )

@router.get("/{repository_id}/hybrid-search")
def hybrid_search_api(
    repository_id: str,
    query: str,
    top_k: int = 5
):
    try:
        return hybrid_search_repository(
            repository_id=repository_id,
            query=query,
            top_k=top_k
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

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Hybrid search failed: {str(error)}"
        )

@router.get("/{repository_id}/ask")
def ask_repository(
    repository_id: str,
    query: str,
    top_k: int = 5
):
    try:
        return generate_rag_answer(
            repository_id=repository_id,
            query=query,
            top_k=top_k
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

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"RAG answer generation failed: {str(error)}"
        )

@router.get("/{repository_id}/dependencies")
def get_repository_dependencies(
    repository_id: str
):
    try:
        return analyze_repository_dependencies(
            repository_id=repository_id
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

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Dependency analysis failed: {str(error)}"
        )

@router.get("/{repository_id}/dependency-graph")
def get_dependency_graph_api(repository_id: str):
    try:
        return get_saved_dependency_graph(repository_id)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Graph retrieval failed."
        )
@router.post("/{repository_id}/impact-analysis")
def impact_analysis_api(
    repository_id: str,
    request: ImpactAnalysisRequest
):

    try:

        return generate_impact_report(
            repository_id=repository_id,
            target_node=request.target_node,
            proposed_change=request.proposed_change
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

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Impact analysis failed."
        )

@router.post("/{repository_id}/bug-investigation")
def bug_investigation_api(
    repository_id: str,
    request: BugInvestigationRequest
):

    try:

        return generate_bug_report(
            repository_id=repository_id,
            error_text=request.error_text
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

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Bug investigation failed."
        )


@router.get("/{repository_id}/status")
def get_repository_status_api(
    repository_id: str
):
    """
    Retrieve the current processing status
    of a specific repository.
    """

    try:

        return get_repository_status(
            repository_id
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

    except Exception:

        logger.exception(
            "Repository status retrieval failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve repository status."
        )

@router.delete("/{repository_id}")
def remove_repository(repository_id: str):

    try:

        return delete_repository(repository_id)

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        logger.exception(
            "Project removal failed: %s",
            repository_id
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to remove project."
        )