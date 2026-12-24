
import json
import os
import tempfile

from pathlib import Path
from datetime import datetime, timezone

from backend.config import STORAGE_DIR

from backend.services.technology_detection_service import (
    validate_repository_id,
    get_repository_path
)

from backend.services.architecture_analysis_service import (
    analyze_repository_architecture,
    get_repository_architecture_profile
)

from backend.analysis.file_importance_scorer import (
    score_repository_files
)

from backend.analysis.file_priority_classifier import (
    classify_repository_files
)


# ==========================================
# Important File Profile Storage
# ==========================================

IMPORTANT_FILE_PROFILE_DIR = (
    Path(STORAGE_DIR) / "important_file_profiles"
)


# ==========================================
# Load or Generate Architecture Profile
# ==========================================

def load_architecture_profile(
    repository_id: str,
    refresh: bool = False
) -> tuple[dict, str]:

    if refresh:

        profile = analyze_repository_architecture(
            repository_id,
            refresh_technology=True
        )

        return profile, "generated"

    try:

        profile = (
            get_repository_architecture_profile(
                repository_id
            )
        )

        return profile, "cached"

    except FileNotFoundError:

        profile = analyze_repository_architecture(
            repository_id,
            refresh_technology=True
        )

        return profile, "generated"


# ==========================================
# Save Important File Profile
# ==========================================

def save_important_file_profile(
    repository_id: str,
    profile: dict
) -> Path:

    validate_repository_id(repository_id)

    IMPORTANT_FILE_PROFILE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = (
        IMPORTANT_FILE_PROFILE_DIR
        / f"{repository_id}.json"
    )

    temporary_path = None

    try:

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            suffix=".tmp",
            prefix=f"{repository_id}_",
            dir=IMPORTANT_FILE_PROFILE_DIR,
            delete=False
        ) as temporary_file:

            temporary_path = Path(
                temporary_file.name
            )

            json.dump(
                profile,
                temporary_file,
                indent=4,
                ensure_ascii=False
            )

        os.replace(
            temporary_path,
            output_path
        )

    finally:

        if (
            temporary_path is not None
            and temporary_path.exists()
        ):

            temporary_path.unlink()

    return output_path


# ==========================================
# Build Consolidated Summary
# ==========================================

def build_important_file_summary(
    scoring_profile: dict,
    priority_profile: dict
) -> dict:

    scoring_summary = scoring_profile[
        "summary"
    ]

    priority_summary = priority_profile[
        "summary"
    ]

    recommendations = priority_profile[
        "recommendations"
    ]

    highest_ranked_file = (
        scoring_profile["ranked_files"][0]
        if scoring_profile["ranked_files"]
        else None
    )

    first_recommendation = (
        recommendations[0]
        if recommendations
        else None
    )

    total_minutes = priority_summary[
        "estimated_total_review_minutes"
    ]

    core_minutes = priority_summary[
        "estimated_core_review_minutes"
    ]

    return {

        "total_repository_files": (
            scoring_summary[
                "total_repository_files"
            ]
        ),

        "total_ranked_files": (
            scoring_summary[
                "total_ranked_files"
            ]
        ),

        "total_excluded_files": (
            scoring_summary[
                "total_excluded_files"
            ]
        ),

        "total_essential_files": (
            priority_summary[
                "total_essential_files"
            ]
        ),

        "total_recommended_files": (
            priority_summary[
                "total_recommended_priority_files"
            ]
        ),

        "total_supporting_files": (
            priority_summary[
                "total_supporting_files"
            ]
        ),

        "total_optional_files": (
            priority_summary[
                "total_optional_files"
            ]
        ),

        "highest_importance_score": (
            scoring_summary[
                "highest_importance_score"
            ]
        ),

        "average_importance_score": (
            scoring_summary[
                "average_importance_score"
            ]
        ),

        "highest_ranked_file": (
            highest_ranked_file["file_path"]
            if highest_ranked_file
            else None
        ),

        "first_recommended_file": (
            first_recommendation["file_path"]
            if first_recommendation
            else None
        ),

        "primary_notebook": (
            priority_summary[
                "primary_notebook"
            ]
        ),

        "estimated_total_review_minutes": (
            total_minutes
        ),

        "estimated_total_review_hours": (
            round(total_minutes / 60, 2)
        ),

        "estimated_essential_review_minutes": (
            priority_summary[
                "estimated_essential_review_minutes"
            ]
        ),

        "estimated_core_review_minutes": (
            core_minutes
        ),

        "estimated_core_review_hours": (
            round(core_minutes / 60, 2)
        ),

        "dependency_graph_available": (
            scoring_summary[
                "dependency_graph_available"
            ]
        )
    }


# ==========================================
# Collect Important File Warnings
# ==========================================

def collect_important_file_warnings(
    architecture_profile: dict,
    architecture_source: str,
    scoring_profile: dict,
    priority_profile: dict
) -> list[str]:

    warnings = []

    if architecture_source == "cached":

        warnings.append(
            "A cached architecture profile was "
            "used. Its freshness is not verified."
        )

    if architecture_profile.get("status") == "partial":

        warnings.append(
            "The source architecture analysis "
            "is partial."
        )

    warnings.extend(
        architecture_profile.get(
            "warnings", []
        )
    )

    warnings.extend(
        scoring_profile.get(
            "warnings", []
        )
    )

    warnings.extend(
        priority_profile.get(
            "warnings", []
        )
    )

    return list(
        dict.fromkeys(warnings)
    )


# ==========================================
# Determine Profile Status
# ==========================================

def determine_important_file_status(
    architecture_profile: dict,
    scoring_profile: dict
) -> str:

    if scoring_profile["summary"][
        "total_ranked_files"
    ] == 0:

        return "no_eligible_files"

    if architecture_profile.get("status") != "completed":

        return "partial"

    if not scoring_profile["summary"][
        "dependency_graph_available"
    ]:

        return "partial"

    return "completed"


# ==========================================
# Unified Important File Identification
# ==========================================

def identify_important_files(
    repository_id: str,
    refresh_architecture: bool = False
) -> dict:

    # Step 1: Validate repository.

    validate_repository_id(repository_id)

    get_repository_path(repository_id)

    # Step 2: Load architecture profile.

    (
        architecture_profile,
        architecture_source
    ) = load_architecture_profile(
        repository_id,
        refresh=refresh_architecture
    )

    # Step 3: Calculate file importance.

    scoring_profile = score_repository_files(
        architecture_profile
    )

    # Step 4: Classify file priorities.

    priority_profile = classify_repository_files(
        scoring_profile
    )

    # Step 5: Build consolidated summary.

    summary = build_important_file_summary(
        scoring_profile,
        priority_profile
    )

    # Step 6: Collect warnings.

    warnings = collect_important_file_warnings(
        architecture_profile,
        architecture_source,
        scoring_profile,
        priority_profile
    )

    # Step 7: Determine analysis status.

    status = determine_important_file_status(
        architecture_profile,
        scoring_profile
    )

    # Step 8: Create unified profile.

    important_file_profile = {

        "repository_id": repository_id,

        "profile_version": "1.0",

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "status": status,

        "architecture_profile_source": (
            architecture_source
        ),

        "architecture_profile_generated_at": (
            architecture_profile.get(
                "generated_at"
            )
        ),

        "summary": summary,

        "scoring_weights": (
            scoring_profile["scoring_weights"]
        ),

        "normalization_metrics": (
            scoring_profile[
                "normalization_metrics"
            ]
        ),

        "priority_levels": (
            priority_profile["priority_levels"]
        ),

        "priority_distribution": (
            priority_profile[
                "priority_distribution"
            ]
        ),

        "recommendations": (
            priority_profile["recommendations"]
        ),

        "grouped_files": (
            priority_profile["grouped_files"]
        ),

        "excluded_files": (
            scoring_profile["excluded_files"]
        ),

        "warnings": warnings,

        "limitations": [

            "File importance is calculated "
            "using rule-based heuristics.",

            "Importance scores are not "
            "confidence percentages.",

            "Review times are approximate "
            "initial reading estimates.",

            "Repository profile freshness "
            "is not automatically verified.",

            "Recommendation order is not yet "
            "dependency-aware.",

            "Developer skills, available time "
            "and assigned tasks are not yet "
            "considered.",

            "Repository code is not executed."
        ]
    }

    # Step 9: Save generated profile.

    save_important_file_profile(
        repository_id,
        important_file_profile
    )

    return important_file_profile


# ==========================================
# Retrieve Saved Important File Profile
# ==========================================

def get_repository_important_file_profile(
    repository_id: str
) -> dict:

    validate_repository_id(repository_id)

    profile_path = (
        IMPORTANT_FILE_PROFILE_DIR
        / f"{repository_id}.json"
    )

    if not profile_path.is_file():

        raise FileNotFoundError(
            "Important file profile not found. "
            "Generate it first."
        )

    with profile_path.open(
        "r",
        encoding="utf-8"
    ) as file:

        profile = json.load(file)

    if not isinstance(profile, dict):

        raise ValueError(
            "Invalid important file profile."
        )

    if profile.get(
        "repository_id"
    ) != repository_id:

        raise ValueError(
            "Important file profile "
            "repository ID mismatch."
        )

    return profile


# ==========================================
# Retrieve Recommendations by Priority
# ==========================================

def get_files_by_priority(
    repository_id: str,
    priority: str,
    limit: int = 20
) -> dict:

    allowed_priorities = {
        "essential",
        "recommended",
        "supporting",
        "optional"
    }

    priority = priority.strip().casefold()

    if priority not in allowed_priorities:

        raise ValueError(
            "Invalid priority level."
        )

    if not 1 <= limit <= 500:

        raise ValueError(
            "Limit must be between 1 and 500."
        )

    profile = (
        get_repository_important_file_profile(
            repository_id
        )
    )

    matching_files = profile.get(
        "grouped_files", {}
    ).get(
        priority, []
    )

    selected_files = matching_files[:limit]

    return {

        "repository_id": repository_id,

        "priority": priority,

        "total_matching_files": len(
            matching_files
        ),

        "returned_files": len(
            selected_files
        ),

        "estimated_review_minutes": sum(
            file["estimated_review_minutes"]
            for file in selected_files
        ),

        "files": selected_files,

        "warnings": profile.get(
            "warnings", []
        )
    }
