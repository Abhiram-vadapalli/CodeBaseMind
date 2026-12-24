
import json
import os
import tempfile

from pathlib import Path
from datetime import datetime, timezone

from backend.config import STORAGE_DIR

from backend.services.technology_detection_service import (
    validate_repository_id,
    get_repository_path,
    scan_repository_files,
    detect_repository_technologies,
    get_repository_technology_profile
)

from backend.services.dependency_graph_service import (
    get_saved_dependency_graph
)

from backend.analysis.repository_structure_analyzer import (
    analyze_repository_structure
)

from backend.analysis.architecture_pattern_detector import (
    detect_architecture_patterns
)

from backend.analysis.application_layer_detector import (
    identify_application_layers
)

from backend.analysis.entry_point_detector import (
    detect_repository_entry_points
)

from backend.analysis.component_relationship_analyzer import (
    analyze_component_relationships
)


# ==========================================
# Architecture Profile Storage
# ==========================================

ARCHITECTURE_PROFILE_DIR = (
    Path(STORAGE_DIR) / "architecture_profiles"
)


# ==========================================
# Load or Generate Technology Profile
# ==========================================

def load_technology_profile(
    repository_id: str,
    refresh: bool = False
) -> tuple[dict, str]:

    if refresh:

        return (
            detect_repository_technologies(
                repository_id
            ),
            "generated"
        )

    try:

        profile = (
            get_repository_technology_profile(
                repository_id
            )
        )

        return profile, "cached"

    except FileNotFoundError:

        profile = (
            detect_repository_technologies(
                repository_id
            )
        )

        return profile, "generated"


# ==========================================
# Load Existing Dependency Graph
# ==========================================

def load_dependency_profile(
    repository_id: str
) -> dict | None:

    try:

        return get_saved_dependency_graph(
            repository_id
        )

    except FileNotFoundError:

        return None


# ==========================================
# Save Architecture Profile
# ==========================================

def save_architecture_profile(
    repository_id: str,
    profile: dict
) -> Path:

    validate_repository_id(repository_id)

    ARCHITECTURE_PROFILE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = (
        ARCHITECTURE_PROFILE_DIR
        / f"{repository_id}.json"
    )

    temporary_path = None

    try:

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            suffix=".tmp",
            prefix=f"{repository_id}_",
            dir=ARCHITECTURE_PROFILE_DIR,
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
# Build Architecture Summary
# ==========================================

def build_architecture_summary(
    structure_profile: dict,
    technology_profile: dict,
    pattern_profile: dict,
    layer_profile: dict,
    entry_point_profile: dict,
    relationship_profile: dict
) -> dict:

    structure_summary = (
        structure_profile["summary"]
    )

    technology_summary = (
        technology_profile["summary"]
    )

    layer_summary = (
        layer_profile["summary"]
    )

    entry_summary = (
        entry_point_profile["summary"]
    )

    relationship_summary = (
        relationship_profile["summary"]
    )

    primary_entry = (
        entry_point_profile.get(
            "primary_entry_point"
        )
    )

    reading_point = (
        entry_point_profile.get(
            "recommended_reading_point"
        )
    )

    return {
        "total_files": (
            structure_summary["total_files"]
        ),

        "total_directories": (
            structure_summary["total_directories"]
        ),

        "maximum_directory_depth": (
            structure_summary[
                "maximum_directory_depth"
            ]
        ),

        "primary_language": (
            technology_summary.get(
                "primary_language"
            )
        ),

        "total_languages": (
            technology_summary.get(
                "total_languages", 0
            )
        ),

        "total_technologies": (
            technology_summary.get(
                "total_unique_technologies", 0
            )
        ),

        "primary_architecture": (
            pattern_profile[
                "primary_architecture"
            ]
        ),

        "total_architecture_patterns": (
            pattern_profile[
                "total_patterns_detected"
            ]
        ),

        "total_application_layers": (
            layer_summary[
                "total_layers_detected"
            ]
        ),

        "layer_classification_coverage": (
            layer_summary[
                "classification_coverage"
            ]
        ),

        "total_entry_points": (
            entry_summary[
                "total_entry_points"
            ]
        ),

        "total_reading_points": (
            entry_summary[
                "total_reading_points"
            ]
        ),

        "primary_entry_point": (
            primary_entry["file_path"]
            if primary_entry
            else None
        ),

        "primary_entry_point_type": (
            primary_entry["entry_type"]
            if primary_entry
            else None
        ),

        "recommended_reading_point": (
            reading_point["file_path"]
            if reading_point
            else None
        ),

        "dependency_graph_available": (
            relationship_summary[
                "dependency_graph_available"
            ]
        ),

        "total_modules": (
            relationship_summary[
                "total_modules"
            ]
        ),

        "total_module_relationships": (
            relationship_summary[
                "total_module_relationships"
            ]
        ),

        "total_layer_relationships": (
            relationship_summary[
                "total_layer_relationships"
            ]
        ),

        "total_foundational_modules": (
            relationship_summary[
                "total_foundational_candidates"
            ]
        ),

        "total_isolated_modules": (
            relationship_summary[
                "total_isolated_modules"
            ]
        ),

        "total_circular_dependency_groups": (
            relationship_summary[
                "total_circular_dependency_groups"
            ]
        )
    }


# ==========================================
# Collect Analysis Warnings
# ==========================================

def collect_architecture_warnings(
    scan_result: dict,
    technology_profile: dict,
    technology_source: str,
    pattern_profile: dict,
    layer_profile: dict,
    entry_point_profile: dict,
    relationship_profile: dict
) -> list[str]:

    warnings = []

    if scan_result.get("scan_truncated"):

        warnings.append(
            "Repository scan reached its "
            "configured resource limits."
        )

    if technology_source == "cached":

        warnings.append(
            "A cached technology profile was used. "
            "Its freshness has not been verified."
        )

    profiles = [
        ("Technology", technology_profile),
        ("Architecture Pattern", pattern_profile),
        ("Application Layer", layer_profile),
        ("Entry Point", entry_point_profile),
        ("Component Relationship", relationship_profile)
    ]

    for source, profile in profiles:

        for warning in profile.get(
            "warnings", []
        ):

            warnings.append(
                f"{source}: {warning}"
            )

    return list(
        dict.fromkeys(warnings)
    )


# ==========================================
# Determine Analysis Status
# ==========================================

def determine_analysis_status(
    scan_result: dict,
    technology_profile: dict,
    entry_point_profile: dict,
    relationship_profile: dict
) -> str:

    if scan_result.get("scan_truncated"):

        return "partial"

    if technology_profile.get("status") == "partial":

        return "partial"

    if entry_point_profile["summary"][
        "total_failed_files"
    ] > 0:

        return "partial"

    if not relationship_profile["summary"][
        "dependency_graph_available"
    ]:

        return "partial"

    return "completed"


# ==========================================
# Unified Architecture Analysis
# ==========================================

def analyze_repository_architecture(
    repository_id: str,
    refresh_technology: bool = False
) -> dict:

    # Step 1: Validate repository

    validate_repository_id(repository_id)

    repository_path = get_repository_path(
        repository_id
    )

    # Step 2: Scan repository files

    scan_result = scan_repository_files(
        repository_path
    )

    file_paths = scan_result["file_paths"]

    # Step 3: Load technology profile

    (
        technology_profile,
        technology_source
    ) = load_technology_profile(
        repository_id,
        refresh=refresh_technology
    )

    # Step 4: Analyze repository structure

    structure_profile = (
        analyze_repository_structure(
            file_paths
        )
    )

    # Step 5: Detect architecture patterns

    pattern_profile = (
        detect_architecture_patterns(
            structure_profile,
            technology_profile
        )
    )

    # Step 6: Identify application layers

    layer_profile = (
        identify_application_layers(
            structure_profile,
            technology_profile
        )
    )

    # Step 7: Detect application entry points

    entry_point_profile = (
        detect_repository_entry_points(
            repository_path,
            structure_profile
        )
    )

    # Step 8: Load dependency graph

    dependency_profile = (
        load_dependency_profile(
            repository_id
        )
    )

    # Step 9: Analyze component relationships

    relationship_profile = (
        analyze_component_relationships(
            structure_profile,
            layer_profile,
            dependency_profile
        )
    )

    # Step 10: Build summary

    summary = build_architecture_summary(
        structure_profile,
        technology_profile,
        pattern_profile,
        layer_profile,
        entry_point_profile,
        relationship_profile
    )

    # Step 11: Collect warnings

    warnings = collect_architecture_warnings(
        scan_result,
        technology_profile,
        technology_source,
        pattern_profile,
        layer_profile,
        entry_point_profile,
        relationship_profile
    )

    # Step 12: Determine analysis status

    status = determine_analysis_status(
        scan_result,
        technology_profile,
        entry_point_profile,
        relationship_profile
    )

    # Step 13: Create unified profile

    architecture_profile = {
        "repository_id": repository_id,

        "profile_version": "1.0",

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "status": status,

        "technology_profile_source": (
            technology_source
        ),

        "technology_profile_generated_at": (
            technology_profile.get(
                "generated_at"
            )
        ),

        "summary": summary,

        "repository_structure": (
            structure_profile
        ),

        "technology_stack": (
            technology_profile.get(
                "technology_stack", {}
            )
        ),

        "architecture_patterns": (
            pattern_profile
        ),

        "application_layers": (
            layer_profile
        ),

        "entry_points": (
            entry_point_profile
        ),

        "component_relationships": (
            relationship_profile
        ),

        "scan_details": {
            "total_files": scan_result.get(
                "total_files", 0
            ),

            "total_bytes": scan_result.get(
                "total_bytes", 0
            ),

            "scan_truncated": scan_result.get(
                "scan_truncated", False
            )
        },

        "warnings": warnings,

        "limitations": [
            "Architecture is inferred from "
            "static repository evidence.",

            "Repository code is not executed.",

            "Architecture scores are rule-based "
            "and are not statistical probabilities.",

            "Technology and dependency profiles "
            "may represent different repository states.",

            "Dependency coverage is limited "
            "by the existing graph engine.",

            "Runtime behavior and deployment "
            "topology are not verified.",

            "Profile completion does not imply "
            "complete architectural accuracy."
        ]
    }

    # Step 14: Save architecture profile

    save_architecture_profile(
        repository_id,
        architecture_profile
    )

    return architecture_profile


# ==========================================
# Retrieve Saved Architecture Profile
# ==========================================

def get_repository_architecture_profile(
    repository_id: str
) -> dict:

    validate_repository_id(repository_id)

    profile_path = (
        ARCHITECTURE_PROFILE_DIR
        / f"{repository_id}.json"
    )

    if not profile_path.is_file():

        raise FileNotFoundError(
            "Repository architecture profile "
            "not found. Generate it first."
        )

    with profile_path.open(
        "r",
        encoding="utf-8"
    ) as file:

        profile = json.load(file)

    if not isinstance(profile, dict):

        raise ValueError(
            "Invalid architecture profile."
        )

    if profile.get(
        "repository_id"
    ) != repository_id:

        raise ValueError(
            "Architecture profile repository "
            "ID mismatch."
        )

    return profile
