
from collections import Counter


# ==========================================
# Priority Configuration
# ==========================================

PRIORITY_LEVELS = {
    "essential": 1,
    "recommended": 2,
    "supporting": 3,
    "optional": 4
}


STRONG_ENTRY_POINT_TYPES = {
    "fastapi_application",
    "flask_application",
    "python_main_guard",
    "package_startup_scripts"
}


CORE_LAYERS = {
    "api",
    "service",
    "ingestion",
    "retrieval",
    "generation",
    "analysis",
    "database",
    "model",
    "presentation",
    "machine_learning"
}


SUPPORTING_CATEGORIES = {
    "data",
    "configuration",
    "dependency",
    "infrastructure",
    "test"
}


# ==========================================
# Layer-Specific Learning Objectives
# ==========================================

LAYER_LEARNING_OBJECTIVES = {

    "api": [
        "Understand available endpoints.",
        "Identify request and response structures.",
        "Trace calls to business logic."
    ],

    "service": [
        "Understand the business logic.",
        "Identify service responsibilities.",
        "Trace interactions with other modules."
    ],

    "ingestion": [
        "Understand how input data is collected.",
        "Identify preprocessing and validation steps.",
        "Trace how processed data moves downstream."
    ],

    "retrieval": [
        "Understand the retrieval workflow.",
        "Identify search and ranking mechanisms.",
        "Understand how relevant results are returned."
    ],

    "generation": [
        "Understand the response generation workflow.",
        "Identify prompt construction and model usage.",
        "Understand how generated responses are handled."
    ],

    "analysis": [
        "Understand the analysis algorithms.",
        "Identify inputs and expected outputs.",
        "Review assumptions and limitations."
    ],

    "database": [
        "Understand database interactions.",
        "Identify persistence and retrieval operations.",
        "Review data access responsibilities."
    ],

    "model": [
        "Understand domain entities.",
        "Identify relationships and constraints.",
        "Review how application data is represented."
    ],

    "presentation": [
        "Understand the user interface structure.",
        "Identify component responsibilities.",
        "Trace interactions with application services."
    ],

    "notebook": [
        "Understand the notebook's objective.",
        "Trace data preparation and analysis steps.",
        "Review outputs and analytical conclusions."
    ],

    "data": [
        "Understand the dataset structure.",
        "Identify important columns and data types.",
        "Determine how the dataset is used."
    ],

    "configuration": [
        "Understand application configuration.",
        "Identify required settings and dependencies.",
        "Review environment-specific requirements."
    ],

    "validation": [
        "Understand input validation rules.",
        "Identify accepted data structures.",
        "Review constraints and error handling."
    ],

    "testing": [
        "Understand expected application behavior.",
        "Review test cases and assertions.",
        "Identify important validation scenarios."
    ],

    "infrastructure": [
        "Understand deployment configuration.",
        "Identify infrastructure requirements.",
        "Review application startup settings."
    ],

    "documentation": [
        "Understand the repository's purpose.",
        "Review setup and usage instructions.",
        "Identify documented architectural decisions."
    ],

    "utility": [
        "Understand reusable helper functions.",
        "Identify shared responsibilities.",
        "Review how other modules use these utilities."
    ],

    "machine_learning": [
        "Understand the model workflow.",
        "Identify training or inference responsibilities.",
        "Review evaluation and preprocessing requirements."
    ]
}


# ==========================================
# Estimated Initial Review Time
# ==========================================

CATEGORY_REVIEW_MINUTES = {
    "source_code": 20,
    "notebook": 30,
    "documentation": 10,
    "configuration": 10,
    "dependency": 5,
    "infrastructure": 15,
    "test": 15,
    "data": 10
}


# ==========================================
# Calculate Relative Importance
# ==========================================

def calculate_relative_importance(
    importance_score: float,
    highest_score: float
) -> float:

    if highest_score <= 0:
        return 0.0

    return round(
        min(
            100.0,
            max(
                0.0,
                importance_score / highest_score * 100
            )
        ),
        2
    )


# ==========================================
# Identify Highest-Ranked Notebook
# ==========================================

def find_primary_notebook(
    ranked_files: list[dict]
) -> str | None:

    notebooks = [
        file
        for file in ranked_files
        if file["category"] == "notebook"
    ]

    if not notebooks:
        return None

    primary_notebook = min(
        notebooks,
        key=lambda file: (
            -file["importance_score"],
            file["file_path"]
        )
    )

    return primary_notebook["file_path"]


# ==========================================
# Classify Individual File Priority
# ==========================================

def classify_file_priority(
    file: dict,
    relative_importance: float,
    primary_notebook: str | None
) -> tuple[str, str]:

    file_path = file["file_path"]

    filename = file["file_name"].casefold()

    category = file["category"]

    layer_id = file["layer_id"]

    entry_types = set(
        file.get("entry_point_types", [])
    )

    importance_score = file["importance_score"]

    # Rule 1: Important documentation

    if (
        category == "documentation"
        and filename.startswith("readme")
    ):

        return (
            "essential",
            "README documentation provides "
            "an initial repository overview."
        )

    # Rule 2: Strong startup evidence

    if entry_types.intersection(
        STRONG_ENTRY_POINT_TYPES
    ):

        return (
            "essential",
            "Contains strong application "
            "entry point evidence."
        )

    # Rule 3: Primary notebook

    if (
        category == "notebook"
        and file_path == primary_notebook
    ):

        return (
            "essential",
            "Highest-ranked notebook and "
            "a primary analysis starting point."
        )

    # Rule 4: Supporting repository files

    if category in SUPPORTING_CATEGORIES:

        return (
            "supporting",
            "Supports application setup, "
            "validation, infrastructure or data."
        )

    # Rule 5: Highly ranked core modules

    if (
        layer_id in CORE_LAYERS
        and relative_importance >= 80
        and importance_score >= 30
    ):

        return (
            "essential",
            "Highly ranked core implementation "
            "with architectural importance."
        )

    # Rule 6: Additional notebooks

    if category == "notebook":

        return (
            "recommended",
            "Contains additional notebook "
            "analysis or implementation."
        )

    # Rule 7: Other application entry candidates

    if entry_types:

        return (
            "recommended",
            "Contains application entry "
            "point candidate evidence."
        )

    # Rule 8: Core implementation files

    if (
        layer_id in CORE_LAYERS
        and importance_score >= 15
    ):

        return (
            "recommended",
            "Contains relevant application "
            "implementation responsibilities."
        )

    # Rule 9: Additional documentation

    if category == "documentation":

        return (
            "recommended",
            "Provides additional repository "
            "documentation."
        )

    # Rule 10: Supporting implementation

    if (
        importance_score >= 10
        or layer_id == "utility"
    ):

        return (
            "supporting",
            "Contains supporting architectural "
            "or implementation evidence."
        )

    # Rule 11: Default classification

    return (
        "optional",
        "Limited evidence of initial "
        "onboarding importance."
    )


# ==========================================
# Generate Learning Objectives
# ==========================================

def generate_learning_objectives(
    file: dict
) -> list[str]:

    layer_id = file["layer_id"]

    objectives = list(
        LAYER_LEARNING_OBJECTIVES.get(
            layer_id,
            [
                "Understand the purpose of this file.",
                "Identify its main responsibilities.",
                "Determine how it relates to the repository."
            ]
        )
    )

    if file.get("entry_point_types"):

        objectives.insert(
            0,
            "Identify application initialization "
            "or startup responsibilities."
        )

    if file.get("technologies"):

        objectives.append(
            "Review the usage of: "
            + ", ".join(file["technologies"])
        )

    if file.get("incoming_dependencies", 0) > 0:

        objectives.append(
            "Identify modules that depend "
            "on this file."
        )

    if file.get("outgoing_dependencies", 0) > 0:

        objectives.append(
            "Review dependencies used "
            "by this file."
        )

    return list(
        dict.fromkeys(objectives)
    )


# ==========================================
# Estimate Initial Review Time
# ==========================================

def estimate_review_time(
    file: dict
) -> int:

    category = file["category"]

    minutes = CATEGORY_REVIEW_MINUTES.get(
        category,
        10
    )

    incoming = file.get(
        "incoming_dependencies", 0
    )

    outgoing = file.get(
        "outgoing_dependencies", 0
    )

    technologies = len(
        file.get("technologies", [])
    )

    # Additional time for structural complexity.

    minutes += min(
        15,
        (incoming + outgoing) * 2
    )

    minutes += min(
        10,
        technologies * 2
    )

    return min(
        60,
        minutes
    )


# ==========================================
# Build Individual File Recommendation
# ==========================================

def build_file_recommendation(
    file: dict,
    highest_score: float,
    primary_notebook: str | None
) -> dict:

    relative_importance = (
        calculate_relative_importance(
            file["importance_score"],
            highest_score
        )
    )

    priority, priority_reason = (
        classify_file_priority(
            file,
            relative_importance,
            primary_notebook
        )
    )

    return {
        **file,

        "relative_importance": (
            relative_importance
        ),

        "priority": priority,

        "priority_level": (
            PRIORITY_LEVELS[priority]
        ),

        "priority_reason": priority_reason,

        "learning_objectives": (
            generate_learning_objectives(file)
        ),

        "estimated_review_minutes": (
            estimate_review_time(file)
        )
    }


# ==========================================
# Unified File Priority Classification
# ==========================================

def classify_repository_files(
    scoring_profile: dict
) -> dict:

    ranked_files = scoring_profile.get(
        "ranked_files", []
    )

    highest_score = max(
        (
            file["importance_score"]
            for file in ranked_files
        ),
        default=0.0
    )

    primary_notebook = find_primary_notebook(
        ranked_files
    )

    recommendations = [

        build_file_recommendation(
            file,
            highest_score,
            primary_notebook
        )

        for file in ranked_files
    ]

    # Priority first, importance score second.

    recommendations.sort(
        key=lambda file: (
            file["priority_level"],
            -file["importance_score"],
            file["file_path"]
        )
    )

    # Assign recommendation order.

    for position, file in enumerate(
        recommendations,
        start=1
    ):

        file["recommendation_order"] = position

    # Group files by priority.

    grouped_files = {
        priority: []
        for priority in PRIORITY_LEVELS
    }

    for file in recommendations:

        grouped_files[
            file["priority"]
        ].append(file)

    priority_counts = Counter(
        file["priority"]
        for file in recommendations
    )

    priority_distribution = {
        priority: priority_counts.get(
            priority, 0
        )
        for priority in PRIORITY_LEVELS
    }

    total_review_minutes = sum(
        file["estimated_review_minutes"]
        for file in recommendations
    )

    essential_review_minutes = sum(
        file["estimated_review_minutes"]
        for file in grouped_files["essential"]
    )

    recommended_review_minutes = sum(
        file["estimated_review_minutes"]
        for file in grouped_files["recommended"]
    )

    warnings = list(
        scoring_profile.get("warnings", [])
    )

    if not grouped_files["essential"]:

        warnings.append(
            "No files met the essential "
            "priority classification rules."
        )

    if not recommendations:

        warnings.append(
            "No eligible repository files "
            "were available for recommendations."
        )

    return {
        "repository_id": scoring_profile.get(
            "repository_id"
        ),

        "summary": {

            "total_recommended_files": len(
                recommendations
            ),

            "total_essential_files": len(
                grouped_files["essential"]
            ),

            "total_recommended_priority_files": len(
                grouped_files["recommended"]
            ),

            "total_supporting_files": len(
                grouped_files["supporting"]
            ),

            "total_optional_files": len(
                grouped_files["optional"]
            ),

            "estimated_total_review_minutes": (
                total_review_minutes
            ),

            "estimated_essential_review_minutes": (
                essential_review_minutes
            ),

            "estimated_core_review_minutes": (
                essential_review_minutes
                + recommended_review_minutes
            ),

            "primary_notebook": primary_notebook
        },

        "priority_distribution": (
            priority_distribution
        ),

        "priority_levels": (
            PRIORITY_LEVELS.copy()
        ),

        "recommendations": recommendations,

        "grouped_files": grouped_files,

        "warnings": list(
            dict.fromkeys(warnings)
        ),

        "limitations": [

            "Priority levels are based on "
            "rule-based architectural evidence.",

            "Review times are heuristic estimates "
            "and do not measure actual learning time.",

            "Relative importance is calculated "
            "within the current repository.",

            "Recommendation order is not yet "
            "a dependency-aware learning sequence.",

            "Developer skills and assigned tasks "
            "are not considered at this stage.",

            "Learning objectives describe suggested "
            "review activities, not verified file behavior."
        ]
    }
