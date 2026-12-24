
# ==========================================
# File Importance Scoring Configuration
# ==========================================

SCORING_WEIGHTS = {
    "entry_point": 25,
    "incoming_dependencies": 25,
    "application_layer": 20,
    "reading_point": 15,
    "technology_evidence": 10,
    "outgoing_dependencies": 5
}


# ==========================================
# Application Layer Importance
# ==========================================

LAYER_IMPORTANCE = {
    "service": 1.0,
    "api": 1.0,
    "ingestion": 0.9,
    "retrieval": 0.9,
    "generation": 0.9,
    "analysis": 0.9,
    "database": 0.9,
    "model": 0.8,
    "presentation": 0.8,
    "machine_learning": 0.9,
    "notebook": 1.0,
    "validation": 0.7,
    "configuration": 0.7,
    "infrastructure": 0.6,
    "utility": 0.5,
    "data": 0.6,
    "documentation": 0.7,
    "testing": 0.5,
    "unclassified": 0.0
}


# ==========================================
# Eligible File Categories
# ==========================================

ELIGIBLE_CATEGORIES = {
    "source_code",
    "notebook",
    "documentation",
    "configuration",
    "dependency",
    "infrastructure",
    "test",
    "data"
}


# ==========================================
# Build Entry Point Score Mapping
# ==========================================

def build_entry_point_mapping(
    architecture_profile: dict
) -> dict:

    mapping = {}

    entries = architecture_profile.get(
        "entry_points", {}
    ).get("entry_points", [])

    for entry in entries:

        file_path = entry["file_path"]

        score = max(
            0,
            min(100, entry.get("score", 0))
        )

        if file_path not in mapping:

            mapping[file_path] = {
                "score": score,
                "entry_types": set()
            }

        mapping[file_path]["score"] = max(
            mapping[file_path]["score"],
            score
        )

        mapping[file_path]["entry_types"].add(
            entry["entry_type"]
        )

    return mapping


# ==========================================
# Build Reading Point Mapping
# ==========================================

def build_reading_point_mapping(
    architecture_profile: dict
) -> dict:

    mapping = {}

    reading_points = architecture_profile.get(
        "entry_points", {}
    ).get("reading_points", [])

    for entry in reading_points:

        file_path = entry["file_path"]

        score = max(
            0,
            min(100, entry.get("score", 0))
        )

        mapping[file_path] = max(
            mapping.get(file_path, 0),
            score
        )

    return mapping


# ==========================================
# Build Module Dependency Mapping
# ==========================================

def build_module_mapping(
    architecture_profile: dict
) -> dict:

    modules = architecture_profile.get(
        "component_relationships", {}
    ).get("modules", [])

    return {
        module["file_path"]: module
        for module in modules
    }


# ==========================================
# Build File Technology Mapping
# ==========================================

def build_file_technology_mapping(
    architecture_profile: dict
) -> dict:

    mapping = {}

    layers = architecture_profile.get(
        "application_layers", {}
    ).get("application_layers", [])

    for layer in layers:

        for file in layer.get("files", []):

            file_path = file["file_path"]

            mapping.setdefault(
                file_path, set()
            ).update(
                file.get("technologies", [])
            )

    return mapping


# ==========================================
# Normalize Numeric Score
# ==========================================

def normalize_score(
    value: float,
    maximum: float,
    weight: float
) -> float:

    if maximum <= 0:
        return 0.0

    ratio = max(
        0.0,
        min(1.0, value / maximum)
    )

    return round(
        ratio * weight,
        2
    )


# ==========================================
# Calculate Individual File Score
# ==========================================

def calculate_file_importance(
    file_record: dict,
    layer_mapping: dict,
    entry_mapping: dict,
    reading_mapping: dict,
    module_mapping: dict,
    technology_mapping: dict,
    maximum_incoming: int,
    maximum_outgoing: int,
    maximum_technologies: int
) -> dict:

    file_path = file_record["file_path"]

    category = file_record["category"]

    layer_id = layer_mapping.get(
        file_path,
        "unclassified"
    )

    entry = entry_mapping.get(
        file_path, {}
    )

    module = module_mapping.get(
        file_path, {}
    )

    technologies = sorted(
        technology_mapping.get(
            file_path, set()
        )
    )

    incoming = module.get(
        "incoming_dependency_count", 0
    )

    outgoing = module.get(
        "outgoing_dependency_count", 0
    )

    reading_score = reading_mapping.get(
        file_path, 0
    )

    # ======================================
    # Calculate Score Components
    # ======================================

    score_breakdown = {

        "entry_point": normalize_score(
            entry.get("score", 0),
            100,
            SCORING_WEIGHTS["entry_point"]
        ),

        "incoming_dependencies": normalize_score(
            incoming,
            maximum_incoming,
            SCORING_WEIGHTS[
                "incoming_dependencies"
            ]
        ),

        "application_layer": round(
            LAYER_IMPORTANCE.get(
                layer_id, 0.0
            ) * SCORING_WEIGHTS[
                "application_layer"
            ],
            2
        ),

        "reading_point": normalize_score(
            reading_score,
            100,
            SCORING_WEIGHTS["reading_point"]
        ),

        "technology_evidence": normalize_score(
            len(technologies),
            maximum_technologies,
            SCORING_WEIGHTS[
                "technology_evidence"
            ]
        ),

        "outgoing_dependencies": normalize_score(
            outgoing,
            maximum_outgoing,
            SCORING_WEIGHTS[
                "outgoing_dependencies"
            ]
        )
    }

    importance_score = round(
        sum(score_breakdown.values()),
        2
    )

    # ======================================
    # Generate Supporting Reasons
    # ======================================

    reasons = []

    if entry:

        reasons.append(
            "Detected application entry point "
            "candidate."
        )

    if incoming > 0:

        reasons.append(
            f"{incoming} detected modules "
            "depend on this file."
        )

    if outgoing > 0:

        reasons.append(
            f"This file has {outgoing} "
            "detected module dependencies."
        )

    if layer_id != "unclassified":

        reasons.append(
            f"Belongs to the {layer_id} layer."
        )

    if reading_score > 0:

        reasons.append(
            "Identified as a developer "
            "reading point."
        )

    if technologies:

        reasons.append(
            "Contains technology evidence for: "
            + ", ".join(technologies)
        )

    if not reasons:

        reasons.append(
            "Limited architectural evidence "
            "is available for this file."
        )

    return {
        "file_path": file_path,

        "file_name": file_record["file_name"],

        "category": category,

        "layer_id": layer_id,

        "importance_score": importance_score,

        "score_breakdown": score_breakdown,

        "incoming_dependencies": incoming,

        "outgoing_dependencies": outgoing,

        "technologies": technologies,

        "entry_point_types": sorted(
            entry.get("entry_types", set())
        ),

        "is_reading_point": reading_score > 0,

        "module_type": module.get(
            "module_type", "unknown"
        ),

        "reasons": reasons
    }


# ==========================================
# Rank Repository Files
# ==========================================

def score_repository_files(
    architecture_profile: dict
) -> dict:

    files = architecture_profile.get(
        "repository_structure", {}
    ).get("files", [])

    layer_mapping = architecture_profile.get(
        "application_layers", {}
    ).get("file_layer_mapping", {})

    entry_mapping = build_entry_point_mapping(
        architecture_profile
    )

    reading_mapping = build_reading_point_mapping(
        architecture_profile
    )

    module_mapping = build_module_mapping(
        architecture_profile
    )

    technology_mapping = (
        build_file_technology_mapping(
            architecture_profile
        )
    )

    # Identify maximum observed values
    # for repository-level normalization.

    maximum_incoming = max(
        (
            module.get(
                "incoming_dependency_count", 0
            )
            for module in module_mapping.values()
        ),
        default=0
    )

    maximum_outgoing = max(
        (
            module.get(
                "outgoing_dependency_count", 0
            )
            for module in module_mapping.values()
        ),
        default=0
    )

    maximum_technologies = max(
        (
            len(technologies)
            for technologies
            in technology_mapping.values()
        ),
        default=0
    )

    ranked_files = []

    excluded_files = []

    for file_record in files:

        if file_record["category"] not in (
            ELIGIBLE_CATEGORIES
        ):

            excluded_files.append({
                "file_path": file_record["file_path"],
                "category": file_record["category"],
                "reason": (
                    "Category excluded from "
                    "default onboarding ranking."
                )
            })

            continue

        result = calculate_file_importance(
            file_record,
            layer_mapping,
            entry_mapping,
            reading_mapping,
            module_mapping,
            technology_mapping,
            maximum_incoming,
            maximum_outgoing,
            maximum_technologies
        )

        ranked_files.append(result)

    # Sort highest importance first.

    ranked_files.sort(
        key=lambda item: (
            -item["importance_score"],
            -item["incoming_dependencies"],
            item["file_path"]
        )
    )

    # Assign ranking positions.

    for rank, file in enumerate(
        ranked_files, start=1
    ):

        file["rank"] = rank

    warnings = []

    graph_available = architecture_profile.get(
        "component_relationships", {}
    ).get("summary", {}).get(
        "dependency_graph_available", False
    )

    if not graph_available:

        warnings.append(
            "Dependency graph is unavailable. "
            "Dependency-based scoring is limited."
        )

    elif maximum_incoming == 0 and maximum_outgoing == 0:

        warnings.append(
            "No cross-file dependencies were "
            "detected. Dependency scores are zero."
        )

    if architecture_profile.get("status") == "partial":

        warnings.append(
            "The architecture profile is partial."
        )

    return {
        "repository_id": architecture_profile.get(
            "repository_id"
        ),

        "summary": {
            "total_repository_files": len(files),

            "total_ranked_files": len(
                ranked_files
            ),

            "total_excluded_files": len(
                excluded_files
            ),

            "highest_importance_score": (
                ranked_files[0]["importance_score"]
                if ranked_files
                else 0.0
            ),

            "average_importance_score": (
                round(
                    sum(
                        file["importance_score"]
                        for file in ranked_files
                    ) / len(ranked_files),
                    2
                )
                if ranked_files
                else 0.0
            ),

            "dependency_graph_available": (
                graph_available
            )
        },

        "scoring_weights": SCORING_WEIGHTS.copy(),

        "normalization_metrics": {
            "maximum_incoming_dependencies": (
                maximum_incoming
            ),

            "maximum_outgoing_dependencies": (
                maximum_outgoing
            ),

            "maximum_file_technologies": (
                maximum_technologies
            )
        },

        "ranked_files": ranked_files,

        "excluded_files": excluded_files,

        "warnings": warnings,

        "limitations": [
            "Importance scores are rule-based "
            "prioritization metrics.",

            "Scores are not confidence percentages.",

            "Missing dependency evidence can "
            "reduce file importance scores.",

            "Scores are normalized within the "
            "current repository.",

            "Developer-specific priorities "
            "are not applied at this stage.",

            "Excluded files may still be relevant "
            "to particular development tasks."
        ]
    }
