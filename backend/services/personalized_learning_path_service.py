
import json
import logging

from copy import deepcopy
from datetime import datetime, timezone
from time import perf_counter

from backend.schemas.developer_profile import (
    DeveloperProfile
)

from backend.services.technology_detection_service import (
    validate_repository_id,
    get_repository_path
)

from backend.services.skill_gap_service import (
    analyze_repository_skill_gaps
)

from backend.services.dependency_learning_service import (
    generate_repository_learning_order
)

from backend.analysis.learning_activity_generator import (
    generate_learning_activities,
    validate_activity_input_profiles
)

from backend.analysis.experience_personalizer import (
    personalize_learning_activities_by_experience
)

from backend.analysis.learning_preference_personalizer import (
    personalize_learning_activities_by_preference
)

from backend.analysis.learning_relevance_analyzer import (
    analyze_learning_activity_relevances
)

from backend.analysis.learning_time_estimator import (
    estimate_learning_time
)

from backend.analysis.activity_dependency_manager import (
    manage_activity_dependencies
)

from backend.analysis.learning_budget_allocator import (
    allocate_learning_budget
)

from backend.analysis.daily_schedule_generator import (
    generate_daily_learning_schedule
)

from backend.analysis.learning_path_validator import (
    finalize_validated_learning_path
)


logger = logging.getLogger(__name__)

PROFILE_VERSION = "1.0"


# ==========================================
# Learning Path Generation Error
# ==========================================

class LearningPathGenerationError(RuntimeError):

    def __init__(self, stage: str, message: str):

        self.stage = stage

        super().__init__(
            f"Learning path generation failed "
            f"at stage '{stage}': {message}"
        )


# ==========================================
# Validate Service Inputs
# ==========================================

def validate_learning_path_inputs(
    repository_id: str,
    developer_profile: DeveloperProfile,
    refresh_profiles: bool,
    max_stage_minutes: int
) -> None:

    validate_repository_id(repository_id)

    get_repository_path(repository_id)

    if not isinstance(
        developer_profile,
        DeveloperProfile
    ):

        raise ValueError(
            "developer_profile must be a DeveloperProfile instance."
        )

    if type(refresh_profiles) is not bool:

        raise ValueError(
            "refresh_profiles must be a boolean."
        )

    if (
        type(max_stage_minutes) is not int
        or not 30 <= max_stage_minutes <= 720
    ):

        raise ValueError(
            "max_stage_minutes must be between 30 and 720."
        )


# ==========================================
# Execute Pipeline Stage
# ==========================================

def execute_pipeline_stage(
    stage_name: str,
    function,
    execution_log: list[dict],
    *args,
    **kwargs
) -> dict:

    start_time = perf_counter()

    logger.info(
        "Executing learning path stage: %s",
        stage_name
    )

    try:

        result = function(*args, **kwargs)

        if not isinstance(result, dict):

            raise TypeError(
                "Pipeline stage must return a dictionary."
            )

        if not result.get(
            "validation", {}
        ).get("is_valid", False):

            raise ValueError(
                "Pipeline stage returned an invalid profile."
            )

    except Exception as error:

        elapsed = round(
            (perf_counter() - start_time) * 1000,
            2
        )

        execution_log.append({

            "stage": stage_name,

            "status": "failed",

            "execution_time_ms": elapsed,

            "error_type": type(error).__name__
        })

        logger.exception(
            "Learning path stage failed: %s",
            stage_name
        )

        raise LearningPathGenerationError(

            stage=stage_name,

            message="Stage execution or validation failed."

        ) from error

    elapsed = round(
        (perf_counter() - start_time) * 1000,
        2
    )

    execution_log.append({

        "stage": stage_name,

        "status": "completed",

        "execution_time_ms": elapsed,

        "output_status": result.get("status")
    })

    return result


# ==========================================
# Prepare Repository Input Profiles
# ==========================================

def prepare_learning_path_profiles(
    repository_id: str,
    developer_profile: DeveloperProfile,
    refresh_profiles: bool,
    max_stage_minutes: int,
    execution_log: list[dict]
) -> tuple[dict, dict]:

    # Generate personalized skill gap analysis.
    # Refresh shared repository profiles here if requested.

    skill_gap_profile = execute_pipeline_stage(

        "skill_gap_analysis",

        analyze_repository_skill_gaps,

        execution_log,

        repository_id=repository_id,

        developer_profile=developer_profile,

        refresh_profiles=refresh_profiles
    )

    # Reuse the architecture and important file
    # profiles prepared by the skill gap service.

    learning_order_profile = execute_pipeline_stage(

        "repository_learning_order",

        generate_repository_learning_order,

        execution_log,

        repository_id=repository_id,

        max_stage_minutes=max_stage_minutes,

        refresh_profiles=False
    )

    # Ensure both services used compatible
    # repository analysis profiles.

    try:

        validate_activity_input_profiles(

            skill_gap_profile,

            learning_order_profile
        )

    except (ValueError, KeyError, TypeError) as error:

        raise LearningPathGenerationError(

            stage="input_profile_consistency",

            message=(
                "Skill gap and learning order profiles "
                "are inconsistent. Regenerate the repository "
                "analysis profiles before retrying."
            )

        ) from error

    return skill_gap_profile, learning_order_profile


# ==========================================
# Build Input Profile Metadata
# ==========================================

def build_input_profile_metadata(
    skill_gap_profile: dict,
    learning_order_profile: dict
) -> dict:

    return {

        "skill_gap_profile_generated_at": (
            skill_gap_profile.get("generated_at")
        ),

        "learning_order_profile_generated_at": (
            learning_order_profile.get("generated_at")
        ),

        "technology_profile_generated_at": (
            skill_gap_profile["input_profiles"].get(
                "technology_profile_generated_at"
            )
        ),

        "architecture_profile_generated_at": (
            learning_order_profile.get(
                "architecture_profile_generated_at"
            )
        ),

        "important_file_profile_generated_at": (
            learning_order_profile.get(
                "important_file_profile_generated_at"
            )
        ),

        "input_profiles_consistent": True
    }


# ==========================================
# Execute Personalized Learning Pipeline
# ==========================================

def execute_learning_path_pipeline(
    skill_gap_profile: dict,
    learning_order_profile: dict,
    execution_log: list[dict]
) -> dict:

    # Stage 1: Generate learning activities.

    profile = execute_pipeline_stage(

        "learning_activity_generation",

        generate_learning_activities,

        execution_log,

        skill_gap_profile,

        learning_order_profile
    )

    # Remaining pipeline stages execute sequentially.

    pipeline = [

        (
            "experience_personalization",
            personalize_learning_activities_by_experience
        ),

        (
            "learning_preference_personalization",
            personalize_learning_activities_by_preference
        ),

        (
            "objective_and_task_relevance",
            analyze_learning_activity_relevances
        ),

        (
            "learning_time_estimation",
            estimate_learning_time
        ),

        (
            "activity_dependency_management",
            manage_activity_dependencies
        ),

        (
            "learning_budget_allocation",
            allocate_learning_budget
        ),

        (
            "daily_schedule_generation",
            generate_daily_learning_schedule
        ),

        (
            "centralized_learning_path_validation",
            finalize_validated_learning_path
        )
    ]

    for stage_name, function in pipeline:

        profile = execute_pipeline_stage(

            stage_name,

            function,

            execution_log,

            profile
        )

    return profile


# ==========================================
# Build Execution Summary
# ==========================================

def build_execution_summary(
    execution_log: list[dict],
    total_execution_time_ms: float
) -> dict:

    completed_stages = [

        stage

        for stage in execution_log

        if stage["status"] == "completed"
    ]

    slowest_stage = max(

        completed_stages,

        key=lambda stage: stage["execution_time_ms"],

        default=None
    )

    return {

        "total_pipeline_stages": len(execution_log),

        "completed_pipeline_stages": len(
            completed_stages
        ),

        "failed_pipeline_stages": sum(

            stage["status"] == "failed"

            for stage in execution_log
        ),

        "total_execution_time_ms": (
            total_execution_time_ms
        ),

        "total_execution_time_seconds": round(

            total_execution_time_ms / 1000,

            3
        ),

        "slowest_stage": (

            slowest_stage["stage"]

            if slowest_stage

            else None
        ),

        "slowest_stage_execution_time_ms": (

            slowest_stage["execution_time_ms"]

            if slowest_stage

            else None
        ),

        "stages": deepcopy(execution_log)
    }


# ==========================================
# Unified Personalized Learning Path Service
# ==========================================

def generate_personalized_learning_path(
    repository_id: str,
    developer_profile: DeveloperProfile,
    refresh_profiles: bool = False,
    max_stage_minutes: int = 120
) -> dict:

    service_start_time = perf_counter()

    validate_learning_path_inputs(

        repository_id,

        developer_profile,

        refresh_profiles,

        max_stage_minutes
    )

    execution_log = []

    # Step 1: Prepare repository analysis profiles.

    skill_gap_profile, learning_order_profile = (
        prepare_learning_path_profiles(

            repository_id,

            developer_profile,

            refresh_profiles,

            max_stage_minutes,

            execution_log
        )
    )

    # Step 2: Record input profile metadata.

    input_profiles = build_input_profile_metadata(

        skill_gap_profile,

        learning_order_profile
    )

    # Step 3: Execute the complete learning pipeline.

    learning_path = execute_learning_path_pipeline(

        skill_gap_profile,

        learning_order_profile,

        execution_log
    )

    # Step 4: Verify final readiness.

    if (

        learning_path["status"]
        != "learning_path_validated"

        or not learning_path["validation"]["is_valid"]
    ):

        raise LearningPathGenerationError(

            stage="final_readiness",

            message="Final learning path validation failed."
        )

    if learning_path["repository_id"] != repository_id:

        raise LearningPathGenerationError(

            stage="final_readiness",

            message="Repository identity mismatch."
        )

    expected_developer = developer_profile.model_dump(
        mode="json"
    )

    expected_developer["total_learning_hours"] = (
        developer_profile.total_learning_hours
    )

    if learning_path["developer_profile"] != expected_developer:

        raise LearningPathGenerationError(

            stage="final_readiness",

            message="Developer profile mismatch."
        )

    # Step 5: Calculate service execution time.

    elapsed = round(

        (perf_counter() - service_start_time) * 1000,

        2
    )

    execution_summary = build_execution_summary(

        execution_log,

        elapsed
    )

    # Step 6: Construct final service response.

    result = deepcopy(learning_path)

    result["profile_version"] = PROFILE_VERSION

    result["generated_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    result["analysis_type"] = (
        "Personalized Developer Learning Path"
    )

    result["input_profiles"] = input_profiles

    result["generation_configuration"] = {

        "refresh_profiles": refresh_profiles,

        "max_stage_minutes": max_stage_minutes,

        "generation_method": (
            "Deterministic personalized learning pipeline"
        ),

        "llm_used": False
    }

    result["pipeline_execution"] = execution_summary

    result["repository_context"] = {

        "skill_gap_summary": deepcopy(
            skill_gap_profile["summary"]
        ),

        "repository_learning_summary": deepcopy(
            learning_order_profile["summary"]
        )
    }

    result["summary"].update({

        "total_pipeline_stages": (
            execution_summary["total_pipeline_stages"]
        ),

        "completed_pipeline_stages": (
            execution_summary["completed_pipeline_stages"]
        ),

        "generation_time_seconds": (
            execution_summary["total_execution_time_seconds"]
        )
    })

    # Step 7: Preserve upstream warnings.

    result["warnings"] = list(dict.fromkeys(

        skill_gap_profile.get("warnings", [])

        + learning_order_profile.get("warnings", [])

        + result.get("warnings", [])
    ))

    result["limitations"] = list(dict.fromkeys(

        skill_gap_profile.get("limitations", [])

        + learning_order_profile.get("limitations", [])

        + result.get("limitations", [])

        + [

            "The learning path is generated using "
            "deterministic analysis and heuristic rules.",

            "Cached repository profiles may not reflect "
            "subsequent repository modifications.",

            "Profile consistency does not establish "
            "repository snapshot freshness.",

            "Practical task recommendations and AI-generated "
            "onboarding explanations are not included yet.",

            "Personalized learning paths are not persisted "
            "by this service."
        ]
    ))

    # Step 8: Verify final response serialization.

    try:

        json.dumps(
            result,
            allow_nan=False
        )

    except (TypeError, ValueError, OverflowError) as error:

        raise LearningPathGenerationError(

            stage="response_serialization",

            message="Final response is not JSON compatible."

        ) from error

    logger.info(

        "Learning path generated successfully for %s",

        repository_id
    )

    return result
