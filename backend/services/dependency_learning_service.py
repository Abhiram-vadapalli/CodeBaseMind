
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
    get_repository_architecture_profile
)

from backend.services.important_file_service import (
    identify_important_files,
    get_repository_important_file_profile
)

from backend.analysis.learning_dependency_graph import (
    build_learning_dependency_graph,
    analyze_learning_dependency_graph
)

from backend.analysis.circular_dependency_handler import (
    condense_learning_dependency_graph,
    analyze_condensed_learning_graph
)

from backend.analysis.priority_topological_sorter import (
    generate_priority_learning_order
)

from backend.analysis.learning_stage_generator import (
    generate_learning_stages
)


# ==========================================
# Learning Order Profile Storage
# ==========================================

LEARNING_ORDER_PROFILE_DIR = (
    Path(STORAGE_DIR) / "learning_order_profiles"
)


# ==========================================
# Load Required Input Profiles
# ==========================================

def load_learning_input_profiles(
    repository_id: str,
    refresh_profiles: bool = False
) -> tuple[dict, dict, str]:

    validate_repository_id(repository_id)

    get_repository_path(repository_id)

    # Regenerate both profiles when requested.

    if refresh_profiles:

        important_files = identify_important_files(
            repository_id=repository_id,
            refresh_architecture=True
        )

        architecture = (
            get_repository_architecture_profile(
                repository_id
            )
        )

        return (
            architecture,
            important_files,
            "generated"
        )

    # Attempt to reuse existing profiles.

    try:

        architecture = (
            get_repository_architecture_profile(
                repository_id
            )
        )

    except FileNotFoundError:

        important_files = identify_important_files(
            repository_id=repository_id,
            refresh_architecture=True
        )

        architecture = (
            get_repository_architecture_profile(
                repository_id
            )
        )

        return (
            architecture,
            important_files,
            "generated"
        )

    try:

        important_files = (
            get_repository_important_file_profile(
                repository_id
            )
        )

    except FileNotFoundError:

        important_files = identify_important_files(
            repository_id=repository_id,
            refresh_architecture=False
        )

        return (
            architecture,
            important_files,
            "generated"
        )

    # Verify both profiles refer to the
    # same architecture analysis.

    architecture_timestamp = architecture.get(
        "generated_at"
    )

    important_file_timestamp = important_files.get(
        "architecture_profile_generated_at"
    )

    if (
        not architecture_timestamp

        or architecture_timestamp
        != important_file_timestamp
    ):

        important_files = identify_important_files(
            repository_id=repository_id,
            refresh_architecture=False
        )

        return (
            architecture,
            important_files,
            "regenerated_for_consistency"
        )

    return (
        architecture,
        important_files,
        "cached"
    )


# ==========================================
# Save Learning Order Profile
# ==========================================

def save_learning_order_profile(
    repository_id: str,
    profile: dict
) -> Path:

    validate_repository_id(repository_id)

    LEARNING_ORDER_PROFILE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    profile_path = (
        LEARNING_ORDER_PROFILE_DIR
        / f"{repository_id}.json"
    )

    temporary_path = None

    try:

        with tempfile.NamedTemporaryFile(

            mode="w",

            encoding="utf-8",

            dir=LEARNING_ORDER_PROFILE_DIR,

            prefix=f"{repository_id}_",

            suffix=".tmp",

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

        # Replace the existing profile only
        # after successful serialization.

        os.replace(
            temporary_path,
            profile_path
        )

    finally:

        if (
            temporary_path is not None

            and temporary_path.exists()
        ):

            temporary_path.unlink()

    return profile_path


# ==========================================
# Build Unified Summary
# ==========================================

def build_learning_order_summary(
    graph_profile: dict,
    condensed_profile: dict,
    order_profile: dict,
    stage_profile: dict
) -> dict:

    graph_summary = graph_profile["summary"]

    condensed_summary = condensed_profile["summary"]

    order_summary = order_profile["summary"]

    stage_summary = stage_profile["summary"]

    return {

        "total_learning_files": order_summary[
            "total_learning_files"
        ],

        "total_learning_relationships": graph_summary[
            "total_learning_relationships"
        ],

        "total_foundational_files": graph_summary[
            "total_foundational_files"
        ],

        "total_independent_files": graph_summary[
            "total_independent_files"
        ],

        "total_learning_groups": condensed_summary[
            "total_learning_groups"
        ],

        "total_group_relationships": condensed_summary[
            "total_group_relationships"
        ],

        "total_circular_groups": condensed_summary[
            "total_circular_groups"
        ],

        "total_files_in_circular_groups": (
            condensed_summary[
                "total_files_in_circular_groups"
            ]
        ),

        "total_learning_stages": stage_summary[
            "total_learning_stages"
        ],

        "total_oversized_stages": stage_summary[
            "total_oversized_stages"
        ],

        "estimated_total_review_minutes": (
            order_summary[
                "estimated_total_review_minutes"
            ]
        ),

        "estimated_total_review_hours": (
            order_summary[
                "estimated_total_review_hours"
            ]
        ),

        "target_max_stage_minutes": stage_summary[
            "target_max_stage_minutes"
        ],

        "first_learning_file": order_summary[
            "first_learning_file"
        ],

        "last_learning_file": order_summary[
            "last_learning_file"
        ],

        "dependency_graph_available": graph_summary[
            "dependency_graph_available"
        ],

        "original_graph_has_cycles": graph_summary[
            "has_circular_dependencies"
        ],

        "condensed_graph_is_acyclic": condensed_summary[
            "is_directed_acyclic_graph"
        ],

        "dependency_order_valid": (
            order_profile["validation"]["is_valid"]
            and stage_profile["validation"]["is_valid"]
        )
    }


# ==========================================
# Collect Learning Profile Warnings
# ==========================================

def collect_learning_warnings(
    architecture: dict,
    important_files: dict,
    graph_profile: dict,
    condensed_profile: dict,
    order_profile: dict,
    stage_profile: dict,
    input_source: str
) -> list[str]:

    warnings = []

    if input_source == "cached":

        warnings.append(
            "Cached architecture and important file "
            "profiles were reused. Repository "
            "freshness has not been verified."
        )

    if input_source == "regenerated_for_consistency":

        warnings.append(
            "The important file profile was "
            "regenerated to match the architecture "
            "profile."
        )

    for profile in [

        architecture,

        important_files,

        graph_profile,

        condensed_profile,

        order_profile,

        stage_profile
    ]:

        warnings.extend(
            profile.get("warnings", [])
        )

    return list(
        dict.fromkeys(warnings)
    )


# ==========================================
# Determine Learning Profile Status
# ==========================================

def determine_learning_order_status(
    architecture: dict,
    important_files: dict,
    summary: dict
) -> str:

    if summary["total_learning_files"] == 0:

        return "no_eligible_files"

    if (
        architecture.get("status") != "completed"

        or important_files.get("status") != "completed"

        or not summary["dependency_graph_available"]
    ):

        return "partial"

    return "completed"


# ==========================================
# Unified Learning Order Generation
# ==========================================

def generate_repository_learning_order(
    repository_id: str,
    max_stage_minutes: int = 120,
    refresh_profiles: bool = False
) -> dict:

    validate_repository_id(repository_id)

    if not 1 <= max_stage_minutes <= 1440:

        raise ValueError(
            "Maximum stage minutes must "
            "be between 1 and 1440."
        )

    get_repository_path(repository_id)

    # ======================================
    # Step 1: Load Input Profiles
    # ======================================

    (
        architecture,

        important_files,

        input_source

    ) = load_learning_input_profiles(

        repository_id,

        refresh_profiles
    )

    # ======================================
    # Step 2: Construct Learning Graph
    # ======================================

    learning_graph = (
        build_learning_dependency_graph(
            architecture,
            important_files
        )
    )

    graph_profile = (
        analyze_learning_dependency_graph(
            learning_graph
        )
    )

    # ======================================
    # Step 3: Handle Circular Dependencies
    # ======================================

    condensed_graph = (
        condense_learning_dependency_graph(
            learning_graph
        )
    )

    condensed_profile = (
        analyze_condensed_learning_graph(
            condensed_graph
        )
    )

    # ======================================
    # Step 4: Generate Learning Order
    # ======================================

    order_profile = (
        generate_priority_learning_order(
            condensed_graph
        )
    )

    # ======================================
    # Step 5: Generate Learning Stages
    # ======================================

    stage_profile = generate_learning_stages(

        order_profile,

        max_stage_minutes=max_stage_minutes
    )

    # ======================================
    # Step 6: Aggregate Summary
    # ======================================

    summary = build_learning_order_summary(

        graph_profile,

        condensed_profile,

        order_profile,

        stage_profile
    )

    # ======================================
    # Step 7: Validate File Preservation
    # ======================================

    expected_files = [

        file["file_path"]

        for file in important_files.get(
            "recommendations", []
        )
    ]

    ordered_files = [

        file["file_path"]

        for file in order_profile[
            "file_learning_sequence"
        ]
    ]

    staged_files = [

        file_path

        for stage in stage_profile[
            "learning_stages"
        ]

        for file_path in stage["file_paths"]
    ]

    file_preservation_valid = (

        len(expected_files) == len(ordered_files)

        and set(expected_files) == set(ordered_files)

        and len(ordered_files) == len(set(ordered_files))

        and ordered_files == staged_files
    )

    if not file_preservation_valid:

        raise RuntimeError(
            "Learning order generation failed "
            "file preservation validation."
        )

    # ======================================
    # Step 8: Validate Review Time
    # ======================================

    expected_review_minutes = sum(

        file["estimated_review_minutes"]

        for file in important_files.get(
            "recommendations", []
        )
    )

    review_time_valid = (

        expected_review_minutes

        == order_profile["summary"][
            "estimated_total_review_minutes"
        ]

        == stage_profile["summary"][
            "estimated_total_review_minutes"
        ]
    )

    if not review_time_valid:

        raise RuntimeError(
            "Learning order generation failed "
            "review time validation."
        )

    # ======================================
    # Step 9: Validate Profile Consistency
    # ======================================

    architecture_timestamp = architecture.get(
        "generated_at"
    )

    profile_consistency_valid = (

        bool(architecture_timestamp)

        and architecture_timestamp
        == important_files.get(
            "architecture_profile_generated_at"
        )
    )

    if not profile_consistency_valid:

        raise RuntimeError(
            "Architecture and important file "
            "profiles are inconsistent."
        )

    if not summary["dependency_order_valid"]:

        raise RuntimeError(
            "Learning dependency order validation failed."
        )

    # ======================================
    # Step 10: Collect Warnings
    # ======================================

    warnings = collect_learning_warnings(

        architecture,

        important_files,

        graph_profile,

        condensed_profile,

        order_profile,

        stage_profile,

        input_source
    )

    # ======================================
    # Step 11: Build Final Profile
    # ======================================

    profile = {

        "repository_id": repository_id,

        "profile_version": "1.0",

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "status": determine_learning_order_status(

            architecture,

            important_files,

            summary
        ),

        "input_profile_source": input_source,

        "architecture_profile_generated_at": (
            architecture_timestamp
        ),

        "important_file_profile_generated_at": (
            important_files.get("generated_at")
        ),

        "algorithm": order_profile["algorithm"],

        "summary": summary,

        "node_type_distribution": graph_profile[
            "node_type_distribution"
        ],

        "stage_type_distribution": stage_profile[
            "stage_type_distribution"
        ],

        "sorting_strategy": order_profile[
            "sorting_strategy"
        ],

        "learning_graph": graph_profile,

        "condensed_learning_graph": condensed_profile,

        "learning_group_order": order_profile[
            "learning_group_order"
        ],

        "ordered_learning_groups": order_profile[
            "ordered_learning_groups"
        ],

        "file_learning_sequence": order_profile[
            "file_learning_sequence"
        ],

        "learning_stages": stage_profile[
            "learning_stages"
        ],

        "oversized_stage_ids": stage_profile[
            "oversized_stage_ids"
        ],

        "validation": {

            "is_valid": True,

            "file_preservation_valid": (
                file_preservation_valid
            ),

            "review_time_valid": review_time_valid,

            "profile_consistency_valid": (
                profile_consistency_valid
            ),

            "dependency_order_validation": (
                order_profile["validation"]
            ),

            "learning_stage_validation": (
                stage_profile["validation"]
            )
        },

        "warnings": warnings,

        "limitations": [

            "Learning order is based on detected "
            "static dependency evidence.",

            "Missing dependency relationships "
            "may affect the recommended sequence.",

            "Circular dependencies are grouped "
            "for learning purposes only.",

            "File priorities and review durations "
            "are heuristic estimates.",

            "Stage duration is a flexible target, "
            "not a strict scheduling limit.",

            "Refreshing input profiles does not "
            "rebuild the source dependency graph.",

            "Developer-specific skills, experience "
            "and learning budgets are not applied "
            "at this stage."
        ]
    }

    # ======================================
    # Step 12: Persist Final Profile
    # ======================================

    save_learning_order_profile(
        repository_id,
        profile
    )

    return profile


# ==========================================
# Retrieve Saved Learning Order
# ==========================================

def get_repository_learning_order(
    repository_id: str
) -> dict:

    validate_repository_id(repository_id)

    profile_path = (

        LEARNING_ORDER_PROFILE_DIR

        / f"{repository_id}.json"
    )

    if not profile_path.is_file():

        raise FileNotFoundError(
            "Learning order profile not found. "
            "Generate the repository learning order first."
        )

    with open(
        profile_path,
        "r",
        encoding="utf-8"
    ) as file:

        profile = json.load(file)

    if not isinstance(profile, dict):

        raise ValueError(
            "Invalid learning order profile."
        )

    if profile.get("repository_id") != repository_id:

        raise ValueError(
            "Learning order profile repository "
            "ID does not match."
        )

    return profile


# ==========================================
# Retrieve Individual Learning Stage
# ==========================================

def get_repository_learning_stage(
    repository_id: str,
    stage_number: int
) -> dict:

    validate_repository_id(repository_id)

    if stage_number < 1:

        raise ValueError(
            "Stage number must be greater than zero."
        )

    profile = get_repository_learning_order(
        repository_id
    )

    stages = profile.get(
        "learning_stages", []
    )

    for stage in stages:

        if stage["stage_number"] == stage_number:

            return {

                "repository_id": repository_id,

                "total_learning_stages": len(stages),

                "profile_generated_at": profile[
                    "generated_at"
                ],

                "stage": stage
            }

    raise FileNotFoundError(
        f"Learning stage {stage_number} not found."
    )
