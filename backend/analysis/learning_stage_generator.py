
from collections import Counter


# ==========================================
# Learning Stage Definitions
# ==========================================

STAGE_DEFINITIONS = {

    "orientation": {
        "name": "Repository Orientation",
        "description": (
            "Understand the repository purpose, "
            "structure and documented workflows."
        ),
        "objectives": [
            "Understand the project purpose.",
            "Identify major repository components.",
            "Review available documentation."
        ],
        "completion_criteria": [
            "Explain the repository's purpose.",
            "Identify its major components."
        ]
    },

    "foundation": {
        "name": "Foundational Modules",
        "description": (
            "Understand configuration, shared "
            "resources and prerequisite modules."
        ),
        "objectives": [
            "Understand foundational responsibilities.",
            "Identify shared resources and settings.",
            "Review prerequisite relationships."
        ],
        "completion_criteria": [
            "Explain the foundational modules.",
            "Identify how other modules depend on them."
        ]
    },

    "core": {
        "name": "Core Implementation",
        "description": (
            "Explore the primary implementation "
            "and processing workflows."
        ),
        "objectives": [
            "Understand core implementation logic.",
            "Trace important processing workflows.",
            "Identify major inputs and outputs."
        ],
        "completion_criteria": [
            "Explain the core workflow.",
            "Identify important implementation files."
        ]
    },

    "integration": {
        "name": "Application Integration",
        "description": (
            "Understand how application "
            "components interact and connect."
        ),
        "objectives": [
            "Understand application integration.",
            "Trace interactions between components.",
            "Identify application interfaces."
        ],
        "completion_criteria": [
            "Explain component interactions.",
            "Trace an application workflow."
        ]
    },

    "supporting": {
        "name": "Supporting Exploration",
        "description": (
            "Explore testing, infrastructure "
            "and remaining supporting files."
        ),
        "objectives": [
            "Review supporting responsibilities.",
            "Identify validation and deployment evidence.",
            "Explore remaining relevant files."
        ],
        "completion_criteria": [
            "Explain the purpose of supporting files.",
            "Identify areas requiring further study."
        ]
    }
}


FOUNDATION_LAYERS = {
    "configuration",
    "utility",
    "database",
    "model",
    "data",
    "validation"
}


CORE_LAYERS = {
    "service",
    "ingestion",
    "retrieval",
    "generation",
    "analysis",
    "machine_learning",
    "notebook"
}


INTEGRATION_LAYERS = {
    "api",
    "presentation"
}


# ==========================================
# Classify Individual File Stage
# ==========================================

def classify_file_stage(file: dict) -> str:

    category = file.get("category", "other")

    layer_id = file.get(
        "layer_id", "unclassified"
    )

    if category == "documentation":

        return "orientation"

    if category in {
        "configuration",
        "dependency",
        "data"
    }:

        return "foundation"

    if category in {
        "test",
        "infrastructure"
    }:

        return "supporting"

    if category == "notebook":

        return "core"

    if layer_id in FOUNDATION_LAYERS:

        return "foundation"

    if layer_id in INTEGRATION_LAYERS:

        return "integration"

    if layer_id in CORE_LAYERS:

        return "core"

    if file.get("priority") in {
        "essential",
        "recommended"
    }:

        return "core"

    return "supporting"


# ==========================================
# Classify Complete Learning Group
# ==========================================

def classify_learning_group_stage(
    group: dict
) -> str:

    files = group.get("files", [])

    if not files:

        return "supporting"

    classifications = Counter(
        classify_file_stage(file)
        for file in files
    )

    # Select the most common stage category.
    # Resolve ties using a fixed preference.

    preference = {
        "orientation": 0,
        "foundation": 1,
        "core": 2,
        "integration": 3,
        "supporting": 4
    }

    return min(
        classifications,
        key=lambda stage: (
            -classifications[stage],
            preference[stage]
        )
    )


# ==========================================
# Group Consecutive Learning Units
# ==========================================

def group_consecutive_learning_units(
    ordered_groups: list[dict],
    max_stage_minutes: int = 120
) -> list[dict]:

    if not 1 <= max_stage_minutes <= 1440:

        raise ValueError(
            "Maximum stage minutes must "
            "be between 1 and 1440."
        )

    stages = []

    current_stage = None

    for group in ordered_groups:

        stage_type = (
            classify_learning_group_stage(group)
        )

        group_minutes = group.get(
            "estimated_review_minutes", 0
        )

        if group_minutes < 0:

            raise ValueError(
                "Review time cannot be negative."
            )

        should_create_stage = (

            current_stage is None

            or current_stage["stage_type"]
            != stage_type

            or (
                current_stage["estimated_review_minutes"]
                + group_minutes
                > max_stage_minutes
            )
        )

        if should_create_stage:

            current_stage = {

                "stage_type": stage_type,

                "groups": [],

                "estimated_review_minutes": 0
            }

            stages.append(current_stage)

        current_stage["groups"].append(group)

        current_stage[
            "estimated_review_minutes"
        ] += group_minutes

    return stages


# ==========================================
# Build Stage Learning Objectives
# ==========================================

def build_stage_objectives(
    stage_type: str,
    groups: list[dict]
) -> list[str]:

    objectives = list(
        STAGE_DEFINITIONS[
            stage_type
        ]["objectives"]
    )

    for group in groups:

        for file in group.get("files", []):

            objectives.extend(
                file.get("learning_objectives", [])
            )

    # Remove duplicate objectives while
    # preserving their original order.

    return list(
        dict.fromkeys(objectives)
    )


# ==========================================
# Build Structured Learning Stages
# ==========================================

def build_learning_stages(
    raw_stages: list[dict],
    max_stage_minutes: int
) -> list[dict]:

    stages = []

    group_to_stage_mapping = {}

    cumulative_minutes = 0

    # Assign stage identifiers.

    for position, raw_stage in enumerate(
        raw_stages,
        start=1
    ):

        stage_id = f"stage_{position:03d}"

        for group in raw_stage["groups"]:

            group_to_stage_mapping[
                group["group_id"]
            ] = stage_id

    # Generate detailed stage metadata.

    for position, raw_stage in enumerate(
        raw_stages,
        start=1
    ):

        stage_id = f"stage_{position:03d}"

        stage_type = raw_stage["stage_type"]

        definition = STAGE_DEFINITIONS[
            stage_type
        ]

        groups = raw_stage["groups"]

        files = [

            file

            for group in groups

            for file in group.get("files", [])
        ]

        prerequisite_stages = set()

        for group in groups:

            for prerequisite in group.get(
                "prerequisite_groups", []
            ):

                prerequisite_stage = (
                    group_to_stage_mapping.get(
                        prerequisite
                    )
                )

                if prerequisite_stage is None:

                    raise ValueError(
                        "Unknown prerequisite group: "
                        + prerequisite
                    )

                if prerequisite_stage != stage_id:

                    prerequisite_stages.add(
                        prerequisite_stage
                    )

        minutes = raw_stage[
            "estimated_review_minutes"
        ]

        cumulative_minutes += minutes

        priority_counts = Counter(
            file.get("priority", "optional")
            for file in files
        )

        circular_groups = [

            group["group_id"]

            for group in groups

            if group.get("is_circular", False)
        ]

        warnings = []

        if minutes > max_stage_minutes:

            warnings.append(
                "This stage exceeds the target "
                "review duration because a learning "
                "group was kept intact."
            )

        if circular_groups:

            warnings.append(
                "Study circular dependency groups "
                "as combined learning units."
            )

        stages.append({

            "stage_id": stage_id,

            "stage_number": position,

            "stage_type": stage_type,

            "stage_name": definition["name"],

            "description": definition["description"],

            "total_learning_groups": len(groups),

            "total_files": len(files),

            "learning_group_ids": [
                group["group_id"]
                for group in groups
            ],

            "file_paths": [
                file["file_path"]
                for file in files
            ],

            "prerequisite_stages": sorted(
                prerequisite_stages
            ),

            "previous_stage_id": (
                f"stage_{position - 1:03d}"
                if position > 1
                else None
            ),

            "priority_distribution": {
                priority: priority_counts.get(
                    priority, 0
                )
                for priority in [
                    "essential",
                    "recommended",
                    "supporting",
                    "optional"
                ]
            },

            "estimated_review_minutes": minutes,

            "estimated_review_hours": round(
                minutes / 60, 2
            ),

            "cumulative_review_minutes": (
                cumulative_minutes
            ),

            "learning_objectives": (
                build_stage_objectives(
                    stage_type,
                    groups
                )
            ),

            "completion_criteria": list(
                definition["completion_criteria"]
            ),

            "circular_group_ids": circular_groups,

            "learning_groups": groups,

            "warnings": warnings
        })

    return stages


# ==========================================
# Validate Learning Stage Sequence
# ==========================================

def validate_learning_stages(
    stages: list[dict],
    ordered_groups: list[dict]
) -> dict:

    expected_order = [

        group["group_id"]

        for group in ordered_groups
    ]

    actual_order = [

        group_id

        for stage in stages

        for group_id in stage[
            "learning_group_ids"
        ]
    ]

    stage_positions = {

        stage["stage_id"]: stage["stage_number"]

        for stage in stages
    }

    dependency_violations = []

    for stage in stages:

        for prerequisite in stage[
            "prerequisite_stages"
        ]:

            prerequisite_position = (
                stage_positions.get(prerequisite)
            )

            if (
                prerequisite_position is None

                or prerequisite_position
                >= stage["stage_number"]
            ):

                dependency_violations.append({

                    "stage_id": stage["stage_id"],

                    "prerequisite_stage": prerequisite
                })

    expected_minutes = sum(
        group.get("estimated_review_minutes", 0)
        for group in ordered_groups
    )

    actual_minutes = sum(
        stage["estimated_review_minutes"]
        for stage in stages
    )

    order_preserved = (
        expected_order == actual_order
    )

    review_time_preserved = (
        expected_minutes == actual_minutes
    )

    unique_groups = (
        len(actual_order) == len(set(actual_order))
    )

    return {

        "is_valid": (
            order_preserved
            and review_time_preserved
            and unique_groups
            and not dependency_violations
        ),

        "original_group_order_preserved": (
            order_preserved
        ),

        "review_time_preserved": (
            review_time_preserved
        ),

        "no_duplicate_groups": unique_groups,

        "total_dependency_violations": len(
            dependency_violations
        ),

        "dependency_violations": (
            dependency_violations
        )
    }


# ==========================================
# Unified Learning Stage Generation
# ==========================================

def generate_learning_stages(
    learning_order_profile: dict,
    max_stage_minutes: int = 120
) -> dict:

    if not learning_order_profile.get(
        "validation", {}
    ).get("is_valid", False):

        raise ValueError(
            "A valid learning order profile "
            "is required."
        )

    ordered_groups = learning_order_profile.get(
        "ordered_learning_groups", []
    )

    # Step 1: Group consecutive learning units.

    raw_stages = group_consecutive_learning_units(
        ordered_groups,
        max_stage_minutes
    )

    # Step 2: Generate structured stages.

    stages = build_learning_stages(
        raw_stages,
        max_stage_minutes
    )

    # Step 3: Validate stage sequence.

    validation = validate_learning_stages(
        stages,
        ordered_groups
    )

    if not validation["is_valid"]:

        raise RuntimeError(
            "Learning stage generation failed "
            "sequence validation."
        )

    # Step 4: Calculate summary metrics.

    total_minutes = sum(
        stage["estimated_review_minutes"]
        for stage in stages
    )

    stage_counts = Counter(
        stage["stage_type"]
        for stage in stages
    )

    warnings = list(
        learning_order_profile.get("warnings", [])
    )

    if not stages:

        warnings.append(
            "No learning stages were generated."
        )

    oversized_stages = [

        stage["stage_id"]

        for stage in stages

        if stage["estimated_review_minutes"]
        > max_stage_minutes
    ]

    if oversized_stages:

        warnings.append(
            "Some stages exceed the target "
            "duration to preserve complete "
            "learning groups."
        )

    return {

        "repository_id": learning_order_profile.get(
            "repository_id"
        ),

        "summary": {

            "total_learning_stages": len(stages),

            "total_learning_groups": len(
                ordered_groups
            ),

            "total_learning_files": sum(
                stage["total_files"]
                for stage in stages
            ),

            "estimated_total_review_minutes": (
                total_minutes
            ),

            "estimated_total_review_hours": round(
                total_minutes / 60, 2
            ),

            "target_max_stage_minutes": (
                max_stage_minutes
            ),

            "total_oversized_stages": len(
                oversized_stages
            ),

            "dependency_order_valid": (
                validation["is_valid"]
            )
        },

        "stage_type_distribution": {
            stage_type: stage_counts.get(
                stage_type, 0
            )
            for stage_type in STAGE_DEFINITIONS
        },

        "learning_stages": stages,

        "oversized_stage_ids": oversized_stages,

        "validation": validation,

        "warnings": list(
            dict.fromkeys(warnings)
        ),

        "limitations": [

            "Stage categories are assigned "
            "using rule-based file classifications.",

            "The same stage category may appear "
            "multiple times to preserve dependencies.",

            "Review durations are heuristic estimates.",

            "Circular groups are not split "
            "to satisfy stage duration targets.",

            "Completion criteria are suggested "
            "learning outcomes, not measured mastery.",

            "Developer-specific schedules and "
            "skill gaps are not considered yet."
        ]
    }
