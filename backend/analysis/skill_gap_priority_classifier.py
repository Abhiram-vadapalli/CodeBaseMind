
from collections import Counter

from backend.analysis.technology_alias_normalizer import (
    normalize_technology
)


# ==========================================
# Scoring Configuration
# ==========================================

SCORING_WEIGHTS = {
    "important_file_relevance": 35,
    "application_layer_relevance": 25,
    "technology_usage_coverage": 20,
    "dependency_relevance": 10,
    "evidence_diversity": 10
}


PRIORITY_LEVELS = {
    "critical": 1,
    "high": 2,
    "medium": 3,
    "low": 4
}


LAYER_RELEVANCE = {
    "service": 1.0,
    "api": 1.0,
    "retrieval": 1.0,
    "generation": 1.0,
    "ingestion": 0.9,
    "analysis": 0.9,
    "machine_learning": 1.0,
    "notebook": 0.9,
    "database": 0.9,
    "model": 0.9,
    "presentation": 0.9,
    "validation": 0.7,
    "configuration": 0.7,
    "data": 0.7,
    "utility": 0.6,
    "testing": 0.5,
    "infrastructure": 0.5,
    "documentation": 0.3
}


PRIORITY_RECOMMENDATIONS = {
    "critical": (
        "Prioritize before working on relevant "
        "core repository functionality."
    ),
    "high": (
        "Prioritize during initial onboarding."
    ),
    "medium": (
        "Learn while exploring relevant modules."
    ),
    "low": (
        "Learn when required by a specific task."
    )
}


# ==========================================
# Build Important File Lookup
# ==========================================

def build_important_file_lookup(
    important_file_profile: dict
) -> dict:

    return {
        file["file_path"]: file
        for file in important_file_profile.get(
            "recommendations", []
        )
    }


# ==========================================
# Identify Technology-Associated Files
# ==========================================

def identify_technology_files(
    technology: dict,
    file_lookup: dict
) -> dict:

    technology_key = technology["normalized_key"]

    associated_paths = set(
        technology.get("source_files", [])
    )

    # Include files whose architecture metadata
    # identifies the same technology.

    for file_path, file in file_lookup.items():

        for file_technology in file.get(
            "technologies", []
        ):

            normalized = normalize_technology(
                file_technology
            )

            if normalized["normalized_key"] == technology_key:

                associated_paths.add(file_path)

                break

    matched_files = [
        file_lookup[path]
        for path in sorted(associated_paths)
        if path in file_lookup
    ]

    unmatched_paths = sorted(
        associated_paths - set(file_lookup)
    )

    return {
        "associated_files": matched_files,
        "unmatched_source_files": unmatched_paths,
        "total_associated_files": len(matched_files)
    }


# ==========================================
# Calculate File Importance Score
# ==========================================

def calculate_file_importance_score(
    associated_files: list[dict]
) -> float:

    if not associated_files:
        return 0.0

    highest_importance = max(
        file.get("importance_score", 0)
        for file in associated_files
    )

    normalized = max(
        0.0,
        min(1.0, highest_importance / 100)
    )

    return round(
        normalized
        * SCORING_WEIGHTS["important_file_relevance"],
        2
    )


# ==========================================
# Calculate Application Layer Score
# ==========================================

def calculate_layer_relevance_score(
    associated_files: list[dict]
) -> float:

    if not associated_files:
        return 0.0

    highest_relevance = max(
        LAYER_RELEVANCE.get(
            file.get("layer_id"),
            0.3
        )
        for file in associated_files
    )

    return round(
        highest_relevance
        * SCORING_WEIGHTS["application_layer_relevance"],
        2
    )


# ==========================================
# Calculate Technology Usage Score
# ==========================================

def calculate_usage_coverage_score(
    associated_files: list[dict],
    total_ranked_files: int
) -> float:

    if total_ranked_files <= 0:
        return 0.0

    coverage = min(
        1.0,
        len(associated_files) / total_ranked_files
    )

    return round(
        coverage
        * SCORING_WEIGHTS["technology_usage_coverage"],
        2
    )


# ==========================================
# Calculate Dependency Relevance Score
# ==========================================

def calculate_dependency_relevance_score(
    associated_files: list[dict],
    maximum_incoming_dependencies: int
) -> float:

    if (
        not associated_files
        or maximum_incoming_dependencies <= 0
    ):
        return 0.0

    highest_incoming_dependencies = max(
        file.get("incoming_dependencies", 0)
        for file in associated_files
    )

    normalized = max(
        0.0,
        min(
            1.0,
            highest_incoming_dependencies
            / maximum_incoming_dependencies
        )
    )

    return round(
        normalized
        * SCORING_WEIGHTS["dependency_relevance"],
        2
    )


# ==========================================
# Calculate Evidence Diversity Score
# ==========================================

def calculate_evidence_diversity_score(
    technology: dict
) -> float:

    source_types = set(
        technology.get("source_types", [])
    )

    # Two distinct evidence source types
    # receive the maximum diversity score.

    normalized = min(
        1.0,
        len(source_types) / 2
    )

    return round(
        normalized
        * SCORING_WEIGHTS["evidence_diversity"],
        2
    )


# ==========================================
# Determine Priority Level
# ==========================================

def classify_priority(
    score: float
) -> str:

    if not 0 <= score <= 100:

        raise ValueError(
            "Priority score must be between 0 and 100."
        )

    if score >= 80:
        return "critical"

    if score >= 60:
        return "high"

    if score >= 35:
        return "medium"

    return "low"


# ==========================================
# Determine Recommended Developer Action
# ==========================================

def determine_recommended_action(
    match_status: str
) -> str:

    actions = {
        "explicit_gap": "learn",
        "unreported": "assess_first",
        "conflict": "clarify_declaration",
        "matched": "review_repository_usage"
    }

    return actions[match_status]


# ==========================================
# Generate Priority Reasons
# ==========================================

def generate_priority_reasons(
    technology: dict,
    associated_files: list[dict],
    score_breakdown: dict
) -> list[str]:

    reasons = []

    if associated_files:

        reasons.append(
            f"Associated with {len(associated_files)} "
            "ranked repository files."
        )

        essential_files = [
            file["file_path"]
            for file in associated_files
            if file.get("priority") == "essential"
        ]

        if essential_files:

            reasons.append(
                f"Associated with {len(essential_files)} "
                "essential learning files."
            )

        highest_importance = max(
            file.get("importance_score", 0)
            for file in associated_files
        )

        reasons.append(
            "Highest associated file importance "
            f"score: {highest_importance}."
        )

    else:

        reasons.append(
            "No associated ranked files were identified. "
            "Repository relevance remains uncertain."
        )

    if score_breakdown["dependency_relevance"] > 0:

        reasons.append(
            "Associated files have detected "
            "dependent repository modules."
        )

    source_types = technology.get(
        "source_types", []
    )

    if source_types:

        reasons.append(
            "Technology evidence source types: "
            + ", ".join(sorted(set(source_types)))
        )

    status = technology["match_status"]

    if status == "explicit_gap":

        reasons.append(
            "Developer explicitly reports "
            "being unfamiliar with this technology."
        )

    elif status == "unreported":

        reasons.append(
            "Developer familiarity has not "
            "been established."
        )

    elif status == "conflict":

        reasons.append(
            "Developer skill declarations "
            "require clarification."
        )

    return reasons


# ==========================================
# Score Individual Technology
# ==========================================

def score_technology_priority(
    technology: dict,
    file_lookup: dict,
    maximum_incoming_dependencies: int
) -> dict:

    association = identify_technology_files(
        technology,
        file_lookup
    )

    associated_files = association[
        "associated_files"
    ]

    score_breakdown = {

        "important_file_relevance": (
            calculate_file_importance_score(
                associated_files
            )
        ),

        "application_layer_relevance": (
            calculate_layer_relevance_score(
                associated_files
            )
        ),

        "technology_usage_coverage": (
            calculate_usage_coverage_score(
                associated_files,
                len(file_lookup)
            )
        ),

        "dependency_relevance": (
            calculate_dependency_relevance_score(
                associated_files,
                maximum_incoming_dependencies
            )
        ),

        "evidence_diversity": (
            calculate_evidence_diversity_score(
                technology
            )
        )
    }

    priority_score = round(
        sum(score_breakdown.values()),
        2
    )

    priority = classify_priority(
        priority_score
    )

    action = determine_recommended_action(
        technology["match_status"]
    )

    warnings = []

    if not associated_files:

        warnings.append(
            "Insufficient file-level evidence. "
            "A low score should not be interpreted "
            "as proof that the technology is unimportant."
        )

    if association["unmatched_source_files"]:

        warnings.append(
            "Some technology evidence files "
            "were not present in the ranked file profile."
        )

    return {
        **technology,

        "priority_score": priority_score,

        "priority": priority,

        "priority_level": PRIORITY_LEVELS[
            priority
        ],

        "score_breakdown": score_breakdown,

        "recommended_action": action,

        "learning_recommendation": (
            PRIORITY_RECOMMENDATIONS[priority]
            if action == "learn"
            else {
                "assess_first": (
                    "Assess familiarity before "
                    "assigning learning tasks."
                ),
                "clarify_declaration": (
                    "Resolve conflicting skill "
                    "declarations first."
                ),
                "review_repository_usage": (
                    "Review repository-specific "
                    "usage of this known technology."
                )
            }[action]
        ),

        "total_associated_files": len(
            associated_files
        ),

        "associated_files": [
            {
                "file_path": file["file_path"],
                "importance_score": file.get(
                    "importance_score", 0
                ),
                "file_priority": file.get(
                    "priority", "optional"
                ),
                "layer_id": file.get("layer_id"),
                "incoming_dependencies": file.get(
                    "incoming_dependencies", 0
                )
            }
            for file in associated_files
        ],

        "associated_layers": sorted({
            file["layer_id"]
            for file in associated_files
            if file.get("layer_id")
        }),

        "unmatched_source_files": association[
            "unmatched_source_files"
        ],

        "priority_reasons": generate_priority_reasons(
            technology,
            associated_files,
            score_breakdown
        ),

        "warnings": warnings
    }


# ==========================================
# Unified Skill Gap Priority Classification
# ==========================================

def classify_skill_gap_priorities(
    skill_match_profile: dict,
    important_file_profile: dict
) -> dict:

    repository_id = skill_match_profile.get(
        "repository_id"
    )

    if (
        not repository_id
        or repository_id
        != important_file_profile.get("repository_id")
    ):

        raise ValueError(
            "Skill matching and important file "
            "profiles must belong to the same repository."
        )

    if not skill_match_profile.get(
        "validation", {}
    ).get("is_valid", False):

        raise ValueError(
            "A valid skill matching profile is required."
        )

    # Step 1: Build important file lookup.

    file_lookup = build_important_file_lookup(
        important_file_profile
    )

    # Step 2: Determine repository dependency maximum.

    maximum_incoming_dependencies = max(
        (
            file.get("incoming_dependencies", 0)
            for file in file_lookup.values()
        ),
        default=0
    )

    # Step 3: Score all repository technologies.

    scored_technologies = [
        score_technology_priority(
            technology,
            file_lookup,
            maximum_incoming_dependencies
        )
        for technology in skill_match_profile[
            "technology_matches"
        ]
    ]

    # Step 4: Sort by repository relevance.

    scored_technologies.sort(
        key=lambda technology: (
            technology["priority_level"],
            -technology["priority_score"],
            technology["technology_name"].casefold()
        )
    )

    for rank, technology in enumerate(
        scored_technologies,
        start=1
    ):

        technology["priority_rank"] = rank

    # Step 5: Separate learning and assessment actions.

    confirmed_gaps = [
        technology
        for technology in scored_technologies
        if technology["match_status"] == "explicit_gap"
    ]

    assessment_required = [
        technology
        for technology in scored_technologies
        if technology["match_status"] == "unreported"
    ]

    conflicting_skills = [
        technology
        for technology in scored_technologies
        if technology["match_status"] == "conflict"
    ]

    matched_skills = [
        technology
        for technology in scored_technologies
        if technology["match_status"] == "matched"
    ]

    # Step 6: Group confirmed gaps by priority.

    grouped_gaps = {
        priority: []
        for priority in PRIORITY_LEVELS
    }

    for technology in confirmed_gaps:

        grouped_gaps[
            technology["priority"]
        ].append(technology)

    priority_counts = Counter(
        technology["priority"]
        for technology in confirmed_gaps
    )

    # Step 7: Collect warnings.

    warnings = list(
        skill_match_profile.get("warnings", [])
    )

    warnings.extend(
        important_file_profile.get("warnings", [])
    )

    dependency_graph_available = (
        important_file_profile.get(
            "summary", {}
        ).get(
            "dependency_graph_available", False
        )
    )

    if not dependency_graph_available:

        warnings.append(
            "Dependency graph evidence is unavailable. "
            "Dependency relevance scores may be incomplete."
        )

    if not file_lookup:

        warnings.append(
            "No ranked repository files are available."
        )

    if any(
        not technology["total_associated_files"]
        for technology in scored_technologies
    ):

        warnings.append(
            "Some technologies have insufficient "
            "file-level evidence for reliable prioritization."
        )

    # Step 8: Validate result accounting.

    accounting_valid = (
        len(scored_technologies)
        == len(confirmed_gaps)
        + len(assessment_required)
        + len(conflicting_skills)
        + len(matched_skills)
    )

    if not accounting_valid:

        raise RuntimeError(
            "Skill priority accounting failed."
        )

    # Step 9: Return final priority profile.

    return {
        "repository_id": repository_id,

        "developer_name": skill_match_profile[
            "developer_name"
        ],

        "summary": {
            "total_scored_technologies": len(
                scored_technologies
            ),

            "total_confirmed_skill_gaps": len(
                confirmed_gaps
            ),

            "total_assessment_required": len(
                assessment_required
            ),

            "total_conflicting_skills": len(
                conflicting_skills
            ),

            "total_matched_skills": len(
                matched_skills
            ),

            "total_critical_gaps": priority_counts.get(
                "critical", 0
            ),

            "total_high_priority_gaps": priority_counts.get(
                "high", 0
            ),

            "total_medium_priority_gaps": priority_counts.get(
                "medium", 0
            ),

            "total_low_priority_gaps": priority_counts.get(
                "low", 0
            ),

            "highest_priority_skill_gap": (
                confirmed_gaps[0]["technology_name"]
                if confirmed_gaps
                else None
            ),

            "dependency_graph_available": (
                dependency_graph_available
            )
        },

        "scoring_weights": dict(SCORING_WEIGHTS),

        "priority_levels": dict(PRIORITY_LEVELS),

        "priority_distribution": {
            priority: priority_counts.get(
                priority, 0
            )
            for priority in PRIORITY_LEVELS
        },

        "normalization_metrics": {
            "total_ranked_files": len(file_lookup),

            "maximum_incoming_dependencies": (
                maximum_incoming_dependencies
            )
        },

        "prioritized_skill_gaps": confirmed_gaps,

        "grouped_skill_gaps": grouped_gaps,

        "assessment_required": assessment_required,

        "conflicting_skills": conflicting_skills,

        "matched_skills": matched_skills,

        "scored_technologies": scored_technologies,

        "validation": {
            "is_valid": accounting_valid,

            "skill_accounting_valid": accounting_valid
        },

        "warnings": list(
            dict.fromkeys(warnings)
        ),

        "limitations": [
            "Priority scores are heuristic estimates.",

            "Repository relevance is not developer "
            "proficiency or learning difficulty.",

            "File associations do not establish that "
            "every associated technology is essential.",

            "Missing evidence may reduce priority scores.",

            "Evidence diversity does not measure "
            "statistical confidence.",

            "Role-specific relevance is not applied yet.",

            "Unreported skills require assessment "
            "before being treated as confirmed gaps."
        ]
    }
