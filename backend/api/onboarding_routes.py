
import logging
import re

from fastapi import APIRouter, HTTPException

from sqlalchemy.exc import SQLAlchemyError

from groq import (
    APIConnectionError,
    APIStatusError,
    RateLimitError
)

from backend.schemas.onboarding_requests import (
    ArchitectureAnalysisRequest,
    ImportantFileAnalysisRequest,
    LearningOrderRequest,
    SkillGapAnalysisRequest,
    PersonalizedLearningPathRequest,
    AIOnboardingReportRequest
)

from backend.services.technology_detection_service import (
    detect_repository_technologies,
    get_repository_technology_profile
)

from backend.services.architecture_analysis_service import (
    analyze_repository_architecture,
    get_repository_architecture_profile
)

from backend.services.important_file_service import (
    identify_important_files,
    get_repository_important_file_profile
)

from backend.services.dependency_learning_service import (
    generate_repository_learning_order,
    get_repository_learning_order
)

from backend.services.skill_gap_service import (
    analyze_repository_skill_gaps
)

from backend.services.personalized_learning_path_service import (
    generate_personalized_learning_path
)

from backend.services.ai_onboarding_service import (
    generate_ai_onboarding_report
)


logger = logging.getLogger(__name__)


router = APIRouter(

    prefix="/repositories",

    tags=["Developer Onboarding"]
)


# ==========================================
# Repository ID Validation
# ==========================================

def validate_onboarding_repository_id(
    repository_id: str
) -> None:

    if not re.fullmatch(
        r"repo_[a-f0-9]{32}",
        repository_id
    ):

        raise HTTPException(

            status_code=400,

            detail="Invalid repository ID."
        )


# ==========================================
# Centralized Service Execution
# ==========================================

def execute_onboarding_service(
    service,
    repository_id: str,
    **kwargs
):

    validate_onboarding_repository_id(
        repository_id
    )

    try:

        return service(

            repository_id=repository_id,

            **kwargs
        )

    except HTTPException:

        raise

    except FileNotFoundError:

        raise HTTPException(

            status_code=404,

            detail=(
                "Repository or required analysis "
                "profile was not found."
            )
        )

    except ValueError:

        logger.warning(
            "Onboarding service rejected input: %s",
            service.__name__
        )

        raise HTTPException(

            status_code=400,

            detail=(
                "Invalid onboarding input or "
                "inconsistent repository profiles."
            )
        )

    except RateLimitError:

        raise HTTPException(

            status_code=429,

            detail=(
                "AI provider rate limit exceeded. "
                "Please try again later."
            )
        )

    except APIConnectionError:

        raise HTTPException(

            status_code=503,

            detail=(
                "Unable to connect to the AI provider."
            )
        )

    except APIStatusError:

        logger.exception(
            "AI provider request failed."
        )

        raise HTTPException(

            status_code=502,

            detail="AI provider request failed."
        )

    except SQLAlchemyError:

        logger.exception(
            "Onboarding database operation failed."
        )

        raise HTTPException(

            status_code=503,

            detail=(
                "Repository memory database "
                "is temporarily unavailable."
            )
        )

    except Exception:

        logger.exception(

            "Onboarding service failed: %s",

            service.__name__
        )

        raise HTTPException(

            status_code=500,

            detail=(
                "An unexpected onboarding "
                "processing error occurred."
            )
        )


# ==========================================
# 1. Detect Repository Technologies
# ==========================================

@router.post(
    "/{repository_id}/onboarding/technologies",
    summary="Detect repository technology stack"
)
def detect_technologies(
    repository_id: str
):

    return execute_onboarding_service(

        detect_repository_technologies,

        repository_id
    )


# ==========================================
# 2. Retrieve Technology Profile
# ==========================================

@router.get(
    "/{repository_id}/onboarding/technologies",
    summary="Retrieve saved technology profile"
)
def get_technologies(
    repository_id: str
):

    return execute_onboarding_service(

        get_repository_technology_profile,

        repository_id
    )


# ==========================================
# 3. Analyze Repository Architecture
# ==========================================

@router.post(
    "/{repository_id}/onboarding/architecture",
    summary="Analyze repository architecture"
)
def analyze_architecture(
    repository_id: str,
    request: ArchitectureAnalysisRequest
):

    return execute_onboarding_service(

        analyze_repository_architecture,

        repository_id,

        refresh_technology=request.refresh_technology
    )


# ==========================================
# 4. Retrieve Architecture Profile
# ==========================================

@router.get(
    "/{repository_id}/onboarding/architecture",
    summary="Retrieve saved architecture profile"
)
def get_architecture(
    repository_id: str
):

    return execute_onboarding_service(

        get_repository_architecture_profile,

        repository_id
    )


# ==========================================
# 5. Identify Important Files
# ==========================================

@router.post(
    "/{repository_id}/onboarding/important-files",
    summary="Identify important repository files"
)
def analyze_important_files(
    repository_id: str,
    request: ImportantFileAnalysisRequest
):

    return execute_onboarding_service(

        identify_important_files,

        repository_id,

        refresh_architecture=request.refresh_architecture
    )


# ==========================================
# 6. Retrieve Important Files
# ==========================================

@router.get(
    "/{repository_id}/onboarding/important-files",
    summary="Retrieve important file recommendations"
)
def get_important_files(
    repository_id: str
):

    return execute_onboarding_service(

        get_repository_important_file_profile,

        repository_id
    )


# ==========================================
# 7. Generate Dependency Learning Order
# ==========================================

@router.post(
    "/{repository_id}/onboarding/learning-order",
    summary="Generate dependency-based learning order"
)
def generate_learning_order(
    repository_id: str,
    request: LearningOrderRequest
):

    return execute_onboarding_service(

        generate_repository_learning_order,

        repository_id,

        max_stage_minutes=request.max_stage_minutes,

        refresh_profiles=request.refresh_profiles
    )


# ==========================================
# 8. Retrieve Saved Learning Order
# ==========================================

@router.get(
    "/{repository_id}/onboarding/learning-order",
    summary="Retrieve saved repository learning order"
)
def get_learning_order(
    repository_id: str
):

    return execute_onboarding_service(

        get_repository_learning_order,

        repository_id
    )


# ==========================================
# 9. Analyze Developer Skill Gaps
# ==========================================

@router.post(
    "/{repository_id}/onboarding/skill-gaps",
    summary="Analyze personalized developer skill gaps"
)
def analyze_skill_gaps(
    repository_id: str,
    request: SkillGapAnalysisRequest
):

    return execute_onboarding_service(

        analyze_repository_skill_gaps,

        repository_id,

        developer_profile=request.developer_profile,

        refresh_profiles=request.refresh_profiles
    )


# ==========================================
# 10. Generate Personalized Learning Path
# ==========================================

@router.post(
    "/{repository_id}/onboarding/learning-path",
    summary="Generate personalized developer learning path"
)
def generate_learning_path(
    repository_id: str,
    request: PersonalizedLearningPathRequest
):

    return execute_onboarding_service(

        generate_personalized_learning_path,

        repository_id,

        developer_profile=request.developer_profile,

        refresh_profiles=request.refresh_profiles,

        max_stage_minutes=request.max_stage_minutes
    )


# ==========================================
# 11. Generate AI Onboarding Report
# ==========================================

@router.post(
    "/{repository_id}/onboarding/report",
    summary="Generate AI personalized onboarding report"
)
def generate_onboarding_report(
    repository_id: str,
    request: AIOnboardingReportRequest
):

    return execute_onboarding_service(

        generate_ai_onboarding_report,

        repository_id,

        developer_profile=request.developer_profile,

        refresh_profiles=request.refresh_profiles,

        memory_top_k=request.memory_top_k
    )
