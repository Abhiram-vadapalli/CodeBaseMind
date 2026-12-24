
from datetime import datetime, timezone

from backend.schemas.developer_profile import (
    DeveloperProfile
)

from backend.services.technology_detection_service import (
    validate_repository_id,
    get_repository_path,
    detect_repository_technologies,
    get_repository_technology_profile
)

from backend.services.architecture_analysis_service import (
    get_repository_architecture_profile
)

from backend.services.important_file_service import (
    identify_important_files,
    get_repository_important_file_profile
)

from backend.analysis.developer_skill_matcher import (
    analyze_developer_skill_matches
)

from backend.analysis.skill_gap_priority_classifier import (
    classify_skill_gap_priorities
)

from backend.analysis.role_relevance_analyzer import (
    analyze_role_based_skill_relevance
)


# ==========================================
# Load Repository Input Profiles
# ==========================================

def load_skill_gap_input_profiles(
    repository_id: str,
    refresh_profiles: bool = False
) -> tuple[dict, dict, dict, str]:

    validate_repository_id(repository_id)

    get_repository_path(repository_id)

    input_profile_source = "cached"

    # Refresh technology detection when requested.

    if refresh_profiles:

        technology_profile = (
            detect_repository_technologies(
                repository_id
            )
        )

        important_file_profile = (
            identify_important_files(
                repository_id,
                refresh_architecture=True
            )
        )

        architecture_profile = (
            get_repository_architecture_profile(
                repository_id
            )
        )

        input_profile_source = "generated"

    else:

        try:

            technology_profile = (
                get_repository_technology_profile(
                    repository_id
                )
            )

        except FileNotFoundError:

            technology_profile = (
                detect_repository_technologies(
                    repository_id
                )
            )

            input_profile_source = "generated"

        try:

            architecture_profile = (
                get_repository_architecture_profile(
                    repository_id
                )
            )

            important_file_profile = (
                get_repository_important_file_profile(
                    repository_id
                )
            )

        except FileNotFoundError:

            important_file_profile = (
                identify_important_files(
                    repository_id,
                    refresh_architecture=True
                )
            )

            architecture_profile = (
                get_repository_architecture_profile(
                    repository_id
                )
            )

            input_profile_source = "generated"

    # Check technology and architecture consistency.

    technology_generated_at = (
        technology_profile.get("generated_at")
    )

    architecture_technology_generated_at = (
        architecture_profile.get(
            "technology_profile_generated_at"
        )
    )

    technology_consistent = (

        bool(technology_generated_at)

        and technology_generated_at
        == architecture_technology_generated_at
    )

    if not technology_consistent:

        important_file_profile = (
            identify_important_files(
                repository_id,
                refresh_architecture=True
            )
        )

        architecture_profile = (
            get_repository_architecture_profile(
                repository_id
            )
        )

        input_profile_source = (
            "regenerated_for_consistency"
        )

    # Check architecture and important file consistency.

    architecture_generated_at = (
        architecture_profile.get("generated_at")
    )

    important_file_architecture_generated_at = (
        important_file_profile.get(
            "architecture_profile_generated_at"
        )
    )

    architecture_consistent = (

        bool(architecture_generated_at)

        and architecture_generated_at
        == important_file_architecture_generated_at
    )

    if not architecture_consistent:

        important_file_profile = (
            identify_important_files(
                repository_id,
                refresh_architecture=False
            )
        )

        input_profile_source = (
            "regenerated_for_consistency"
        )

 # Reload the latest technology profile because
# architecture regeneration may have refreshed it.

    technology_profile = get_repository_technology_profile(
    repository_id
)
    return (
    technology_profile,
    architecture_profile,
    important_file_profile,
    input_profile_source
)


# ==========================================
# Validate Input Profile Consistency
# ==========================================

def validate_input_profile_consistency(
    repository_id: str,
    technology_profile: dict,
    architecture_profile: dict,
    important_file_profile: dict
) -> dict:

    profiles = [
        technology_profile,
        architecture_profile,
        important_file_profile
    ]

    repository_ids_valid = all(

        profile.get("repository_id")
        == repository_id

        for profile in profiles
    )

    technology_timestamp = (
        technology_profile.get("generated_at")
    )

    architecture_timestamp = (
        architecture_profile.get("generated_at")
    )

    technology_consistency_valid = (

        bool(technology_timestamp)

        and technology_timestamp
        == architecture_profile.get(
            "technology_profile_generated_at"
        )
    )

    architecture_consistency_valid = (

        bool(architecture_timestamp)

        and architecture_timestamp
        == important_file_profile.get(
            "architecture_profile_generated_at"
        )
    )

    is_valid = (

        repository_ids_valid

        and technology_consistency_valid

        and architecture_consistency_valid
    )

    return {

        "is_valid": is_valid,

        "repository_ids_valid": (
            repository_ids_valid
        ),

        "technology_consistency_valid": (
            technology_consistency_valid
        ),

        "architecture_consistency_valid": (
            architecture_consistency_valid
        )
    }


# ==========================================
# Build Consolidated Skill Gap Summary
# ==========================================

def build_skill_gap_summary(
    skill_match_profile: dict,
    priority_profile: dict,
    role_profile: dict
) -> dict:

    match_summary = skill_match_profile[
        "summary"
    ]

    priority_summary = priority_profile[
        "summary"
    ]

    role_summary = role_profile[
        "summary"
    ]

    return {

        "total_repository_technologies": (
            match_summary[
                "total_repository_technologies"
            ]
        ),

        "total_known_developer_skills": (
            match_summary[
                "total_known_developer_skills"
            ]
        ),

        "total_unfamiliar_developer_skills": (
            match_summary[
                "total_unfamiliar_developer_skills"
            ]
        ),

        "total_matched_skills": (
            match_summary[
                "total_matched_skills"
            ]
        ),

        "total_confirmed_skill_gaps": (
            role_summary[
                "total_confirmed_skill_gaps"
            ]
        ),

        "total_unreported_skills": (
            match_summary[
                "total_unreported_skills"
            ]
        ),

        "total_conflicting_repository_skills": (
            match_summary[
                "total_conflicting_repository_skills"
            ]
        ),

        "total_developer_declaration_conflicts": (
            match_summary[
                "total_developer_declaration_conflicts"
            ]
        ),

        "total_additional_skills": (
            match_summary[
                "total_additional_skills"
            ]
        ),

        "total_potential_skill_gaps": (
            match_summary[
                "total_potential_skill_gaps"
            ]
        ),

        "skill_coverage_percentage": (
            match_summary[
                "skill_coverage_percentage"
            ]
        ),

        "total_critical_gaps": (
            role_summary["total_critical_gaps"]
        ),

        "total_high_priority_gaps": (
            role_summary[
                "total_high_priority_gaps"
            ]
        ),

        "total_medium_priority_gaps": (
            role_summary[
                "total_medium_priority_gaps"
            ]
        ),

        "total_low_priority_gaps": (
            role_summary[
                "total_low_priority_gaps"
            ]
        ),

        "total_increased_priority_gaps": (
            role_summary[
                "total_increased_priority_gaps"
            ]
        ),

        "total_decreased_priority_gaps": (
            role_summary[
                "total_decreased_priority_gaps"
            ]
        ),

        "highest_repository_priority_gap": (
            priority_summary[
                "highest_priority_skill_gap"
            ]
        ),

        "highest_personalized_priority_gap": (
            role_summary[
                "highest_priority_skill_gap"
            ]
        ),

        "total_unmapped_technologies": (
            role_summary[
                "total_unmapped_technologies"
            ]
        ),

        "role_adjustment_applied": (
            role_summary[
                "role_adjustment_applied"
            ]
        ),

        "dependency_graph_available": (
            priority_summary[
                "dependency_graph_available"
            ]
        )
    }


# ==========================================
# Generate Learning Recommendations
# ==========================================

def build_skill_learning_recommendations(
    role_profile: dict
) -> list[dict]:

    recommendations = []

    action_groups = [

        (
            "clarify_declaration",
            role_profile["conflicting_skills"]
        ),

        (
            "learn",
            role_profile["prioritized_skill_gaps"]
        ),

        (
            "assess_first",
            role_profile["assessment_required"]
        ),

        (
            "review_repository_usage",
            role_profile["matched_skills"]
        )
    ]

    for action, technologies in action_groups:

        for technology in technologies:

            recommendations.append({

                "technology_name": (
                    technology["technology_name"]
                ),

                "normalized_key": (
                    technology["normalized_key"]
                ),

                "match_status": (
                    technology["match_status"]
                ),

                "recommended_action": action,

                "repository_priority_score": (
                    technology[
                        "repository_priority_score"
                    ]
                ),

                "role_relevance_score": (
                    technology[
                        "role_relevance_score"
                    ]
                ),

                "personalized_priority_score": (
                    technology[
                        "personalized_priority_score"
                    ]
                ),

                "personalized_priority": (
                    technology[
                        "personalized_priority"
                    ]
                ),

                "personalized_priority_level": (
                    technology[
                        "personalized_priority_level"
                    ]
                ),

                "recommendation": (
                    technology[
                        "personalized_learning_recommendation"
                    ]
                ),

                "associated_files": (
                    technology["associated_files"]
                ),

                "associated_layers": (
                    technology["associated_layers"]
                ),

                "reasons": list(dict.fromkeys(

                    technology.get(
                        "priority_reasons", []
                    )

                    + technology.get(
                        "role_relevance_reasons", []
                    )
                )),

                "warnings": technology.get(
                    "warnings", []
                )
            })

    for position, recommendation in enumerate(
        recommendations,
        start=1
    ):

        recommendation[
            "recommendation_order"
        ] = position

    return recommendations


# ==========================================
# Validate Complete Skill Gap Analysis
# ==========================================

def validate_skill_gap_analysis(
    skill_match_profile: dict,
    priority_profile: dict,
    role_profile: dict,
    recommendations: list[dict]
) -> dict:

    matching_valid = (
        skill_match_profile["validation"][
            "is_valid"
        ]
    )

    priority_valid = (
        priority_profile["validation"][
            "is_valid"
        ]
    )

    role_analysis_valid = (
        role_profile["validation"][
            "is_valid"
        ]
    )

    original_technologies = {

        technology["normalized_key"]:
        technology["match_status"]

        for technology in skill_match_profile[
            "technology_matches"
        ]
    }

    final_technologies = {

        technology["normalized_key"]:
        technology["match_status"]

        for technology in role_profile[
            "analyzed_technologies"
        ]
    }

    technology_preservation_valid = (

        original_technologies
        == final_technologies

        and len(original_technologies)
        == len(
            skill_match_profile[
                "technology_matches"
            ]
        )

        and len(final_technologies)
        == len(
            role_profile[
                "analyzed_technologies"
            ]
        )
    )

    recommendation_keys = [

        recommendation["normalized_key"]

        for recommendation in recommendations
    ]

    recommendation_coverage_valid = (

        set(recommendation_keys)
        == set(final_technologies)

        and len(recommendation_keys)
        == len(set(recommendation_keys))
    )

    expected_actions = {

        "matched": "review_repository_usage",

        "explicit_gap": "learn",

        "unreported": "assess_first",

        "conflict": "clarify_declaration"
    }

    action_consistency_valid = all(

        recommendation["recommended_action"]

        == expected_actions[
            recommendation["match_status"]
        ]

        for recommendation in recommendations
    )

    score_range_valid = all(

        0 <= recommendation[
            "personalized_priority_score"
        ] <= 100

        for recommendation in recommendations
    )

    is_valid = all([

        matching_valid,

        priority_valid,

        role_analysis_valid,

        technology_preservation_valid,

        recommendation_coverage_valid,

        action_consistency_valid,

        score_range_valid
    ])

    return {

        "is_valid": is_valid,

        "skill_matching_valid": matching_valid,

        "priority_classification_valid": (
            priority_valid
        ),

        "role_analysis_valid": (
            role_analysis_valid
        ),

        "technology_preservation_valid": (
            technology_preservation_valid
        ),

        "recommendation_coverage_valid": (
            recommendation_coverage_valid
        ),

        "action_consistency_valid": (
            action_consistency_valid
        ),

        "score_range_valid": score_range_valid
    }


# ==========================================
# Collect Analysis Warnings
# ==========================================

def collect_skill_gap_warnings(
    technology_profile: dict,
    architecture_profile: dict,
    important_file_profile: dict,
    skill_match_profile: dict,
    priority_profile: dict,
    role_profile: dict,
    input_profile_source: str
) -> list[str]:

    warnings = []

    profiles = [

        technology_profile,

        architecture_profile,

        important_file_profile,

        skill_match_profile,

        priority_profile,

        role_profile
    ]

    for profile in profiles:

        warnings.extend(
            profile.get("warnings", [])
        )

    if input_profile_source == "cached":

        warnings.append(
            "Cached repository profiles were used. "
            "Their consistency was checked, but "
            "repository content freshness was not "
            "independently verified."
        )

    elif input_profile_source == (
        "regenerated_for_consistency"
    ):

        warnings.append(
            "Repository input profiles were "
            "regenerated to restore consistency."
        )

    if skill_match_profile["validation"][
        "has_declaration_conflicts"
    ]:

        warnings.append(
            "Developer skill declarations contain "
            "conflicts that require clarification."
        )

    return list(
        dict.fromkeys(warnings)
    )


# ==========================================
# Determine Analysis Status
# ==========================================

def determine_skill_gap_status(
    technology_profile: dict,
    architecture_profile: dict,
    important_file_profile: dict,
    summary: dict
) -> str:

    if not summary[
        "total_repository_technologies"
    ]:

        return "no_detected_technologies"

    upstream_profiles = [

        technology_profile,

        architecture_profile,

        important_file_profile
    ]

    if any(

        profile.get("status") != "completed"

        for profile in upstream_profiles
    ):

        return "partial"

    if not summary[
        "dependency_graph_available"
    ]:

        return "partial"

    if summary[
        "total_developer_declaration_conflicts"
    ]:

        return "requires_clarification"

    return "completed"


# ==========================================
# Unified Repository Skill Gap Analysis
# ==========================================

def analyze_repository_skill_gaps(
    repository_id: str,
    developer_profile: DeveloperProfile,
    refresh_profiles: bool = False
) -> dict:

    # Step 1: Validate input.

    validate_repository_id(repository_id)

    get_repository_path(repository_id)

    if not isinstance(
        developer_profile,
        DeveloperProfile
    ):

        raise TypeError(
            "A valid DeveloperProfile is required."
        )

    # Step 2: Load repository profiles.

    (
        technology_profile,

        architecture_profile,

        important_file_profile,

        input_profile_source

    ) = load_skill_gap_input_profiles(

        repository_id,

        refresh_profiles=refresh_profiles
    )

    # Step 3: Validate profile consistency.

    profile_validation = (
        validate_input_profile_consistency(

            repository_id,

            technology_profile,

            architecture_profile,

            important_file_profile
        )
    )

    if not profile_validation["is_valid"]:

        raise RuntimeError(
            "Repository input profiles are inconsistent. "
            "Regenerate the repository profiles."
        )

    # Step 4: Analyze developer skill matches.

    skill_match_profile = (
        analyze_developer_skill_matches(

            technology_profile,

            developer_profile
        )
    )

    # Step 5: Classify repository skill priorities.

    priority_profile = (
        classify_skill_gap_priorities(

            skill_match_profile,

            important_file_profile
        )
    )

    # Step 6: Personalize priorities by role.

    role_profile = (
        analyze_role_based_skill_relevance(

            priority_profile,

            developer_profile
        )
    )

    # Step 7: Generate consolidated summary.

    summary = build_skill_gap_summary(

        skill_match_profile,

        priority_profile,

        role_profile
    )

    # Step 8: Build learning recommendations.

    recommendations = (
        build_skill_learning_recommendations(
            role_profile
        )
    )

    # Step 9: Validate complete analysis.

    analysis_validation = (
        validate_skill_gap_analysis(

            skill_match_profile,

            priority_profile,

            role_profile,

            recommendations
        )
    )

    if not analysis_validation["is_valid"]:

        raise RuntimeError(
            "Unified skill gap analysis validation failed."
        )

    # Step 10: Collect warnings.

    warnings = collect_skill_gap_warnings(

        technology_profile,

        architecture_profile,

        important_file_profile,

        skill_match_profile,

        priority_profile,

        role_profile,

        input_profile_source
    )

    # Step 11: Determine analysis status.

    status = determine_skill_gap_status(

        technology_profile,

        architecture_profile,

        important_file_profile,

        summary
    )

    # Step 12: Serialize developer profile.

    serialized_developer = (
        developer_profile.model_dump(
            mode="json"
        )
    )

    serialized_developer[
        "total_learning_hours"
    ] = developer_profile.total_learning_hours

    # Step 13: Return unified analysis.

    return {

        "repository_id": repository_id,

        "profile_version": "1.0",

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "status": status,

        "analysis_type": (
            "Personalized Developer Skill Gap Analysis"
        ),

        "input_profile_source": (
            input_profile_source
        ),

        "input_profiles": {

            "technology_profile_generated_at": (
                technology_profile["generated_at"]
            ),

            "architecture_profile_generated_at": (
                architecture_profile["generated_at"]
            ),

            "important_file_profile_generated_at": (
                important_file_profile["generated_at"]
            )
        },

        "developer_profile": serialized_developer,

        "summary": summary,

        "category_skill_coverage": (
            skill_match_profile[
                "category_skill_coverage"
            ]
        ),

        "repository_priority_distribution": (
            priority_profile[
                "priority_distribution"
            ]
        ),

        "personalized_priority_distribution": (
            role_profile[
                "priority_distribution"
            ]
        ),

        "role_relevance_distribution": (
            role_profile[
                "role_relevance_distribution"
            ]
        ),

        "priority_change_distribution": (
            role_profile[
                "priority_change_distribution"
            ]
        ),

        "prioritized_skill_gaps": (
            role_profile[
                "prioritized_skill_gaps"
            ]
        ),

        "grouped_skill_gaps": (
            role_profile[
                "grouped_skill_gaps"
            ]
        ),

        "matched_skills": (
            role_profile["matched_skills"]
        ),

        "assessment_required": (
            role_profile["assessment_required"]
        ),

        "conflicting_skills": (
            role_profile["conflicting_skills"]
        ),

        "additional_skills": (
            skill_match_profile["additional_skills"]
        ),

        "developer_declaration_conflicts": (
            skill_match_profile[
                "normalized_developer_skills"
            ]["conflicts"]
        ),

        "unmapped_technologies": (
            role_profile[
                "unmapped_technologies"
            ]
        ),

        "learning_recommendations": (
            recommendations
        ),

        "analysis_details": {

            "skill_matching": skill_match_profile,

            "priority_classification": (
                priority_profile
            ),

            "role_relevance": role_profile
        },

        "validation": {

            "is_valid": True,

            "input_profile_validation": (
                profile_validation
            ),

            "analysis_validation": (
                analysis_validation
            )
        },

        "warnings": warnings,

        "limitations": [

            "Developer skills are self-reported.",

            "Skill coverage does not establish "
            "actual developer proficiency.",

            "Unreported technologies require "
            "assessment before learning is assigned.",

            "Priority and role relevance scores "
            "are heuristic estimates.",

            "Profile timestamp consistency does "
            "not establish repository snapshot freshness.",

            "Refreshing input profiles does not "
            "rebuild the saved dependency graph.",

            "Learning recommendations are not yet "
            "scheduled according to available hours.",

            "Assigned tasks and learning preferences "
            "are retained for subsequent learning "
            "path personalization.",

            "Personalized skill gap profiles are "
            "request-specific and are not persisted."
        ]
    }
