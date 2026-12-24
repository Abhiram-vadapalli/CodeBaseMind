
from backend.schemas.developer_profile import (
    DeveloperProfile,
    DeveloperRole
)

from backend.services.technology_detection_service import (
    get_repository_technology_profile
)

from backend.services.important_file_service import (
    get_repository_important_file_profile
)

from backend.analysis.developer_skill_matcher import (
    analyze_developer_skill_matches
)

from backend.analysis.skill_gap_priority_classifier import (
    classify_skill_gap_priorities
)

from backend.analysis.role_relevance_analyzer import (
    analyze_role_based_skill_relevance,
    ROLE_TECHNOLOGY_REGISTRY,
    ROLE_LAYER_REGISTRY
)

from backend.test_skill_gap_priority_classifier import (
    create_synthetic_profiles
)


REPOSITORY_ID = "repo_49e00ae59f8e4aa4bdad330ea64068d4"


# ==========================================
# Generate Complete Role Analysis
# ==========================================

def generate_analysis(
    technology_profile,
    important_files,
    developer
):

    matches = analyze_developer_skill_matches(
        technology_profile,
        developer
    )

    priorities = classify_skill_gap_priorities(
        matches,
        important_files
    )

    result = analyze_role_based_skill_relevance(
        priorities,
        developer
    )

    return priorities, result


# ==========================================
# Test Actual Repository
# ==========================================

def test_actual_repository():

    technologies = (
        get_repository_technology_profile(
            REPOSITORY_ID
        )
    )

    important_files = (
        get_repository_important_file_profile(
            REPOSITORY_ID
        )
    )

    developer = DeveloperProfile(

        developer_name="Test Developer",

        experience_level="beginner",

        target_role="data_analyst",

        known_technologies=[
            "Python",
            "Pandas",
            "NumPy"
        ],

        unfamiliar_technologies=[
            "Matplotlib",
            "Seaborn"
        ]
    )

    priorities, result = generate_analysis(
        technologies,
        important_files,
        developer
    )

    assert result["validation"]["is_valid"]

    assert result["summary"][
        "total_confirmed_skill_gaps"
    ] == 2

    assert result["target_role"] == "data_analyst"

    print("[PASS] Actual repository role analysis")

    print("\nACTUAL REPOSITORY SUMMARY")

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    print("\nPERSONALIZED SKILL GAPS")

    for technology in result[
        "prioritized_skill_gaps"
    ]:

        print(

            technology["technology_name"],

            "| Base:",
            technology["repository_priority_score"],

            "| Role:",
            technology["role_relevance_score"],

            "| Personalized:",
            technology["personalized_priority_score"],

            "| Priority:",
            technology["personalized_priority"]
        )


# ==========================================
# Test Supported Developer Roles
# ==========================================

def test_supported_roles():

    expected_roles = {
        role.value
        for role in DeveloperRole
    }

    assert set(
        ROLE_TECHNOLOGY_REGISTRY
    ) == expected_roles

    assert set(
        ROLE_LAYER_REGISTRY
    ) == expected_roles

    print("[PASS] All developer roles supported")


# ==========================================
# Test Role Personalization
# ==========================================

def test_role_personalization():

    technologies, important_files = (
        create_synthetic_profiles()
    )

    backend_developer = DeveloperProfile(

        target_role="backend_developer",

        known_technologies=["Python"],

        unfamiliar_technologies=[
            "FastAPI",
            "Pytest"
        ]
    )

    frontend_developer = DeveloperProfile(

        target_role="frontend_developer",

        known_technologies=["Python"],

        unfamiliar_technologies=[
            "FastAPI",
            "Pytest"
        ]
    )

    _, backend_result = generate_analysis(
        technologies,
        important_files,
        backend_developer
    )

    _, frontend_result = generate_analysis(
        technologies,
        important_files,
        frontend_developer
    )

    backend_fastapi = next(

        technology

        for technology in backend_result[
            "analyzed_technologies"
        ]

        if technology["technology_name"] == "FastAPI"
    )

    frontend_fastapi = next(

        technology

        for technology in frontend_result[
            "analyzed_technologies"
        ]

        if technology["technology_name"] == "FastAPI"
    )

    assert backend_fastapi[
        "role_relevance_score"
    ] == 100.0

    assert frontend_fastapi[
        "role_relevance_score"
    ] == 63.0

    assert backend_fastapi[
        "personalized_priority_score"
    ] == 93.0

    assert frontend_fastapi[
        "personalized_priority_score"
    ] == 81.9

    assert backend_fastapi[
        "personalized_priority_score"
    ] > frontend_fastapi[
        "personalized_priority_score"
    ]

    print("[PASS] Role-specific priority adjustment")

    print("[PASS] Weighted score calculation")


# ==========================================
# Test General Developer
# ==========================================

def test_general_developer():

    technologies, important_files = (
        create_synthetic_profiles()
    )

    developer = DeveloperProfile(

        target_role="general_developer",

        unfamiliar_technologies=[
            "FastAPI",
            "Pytest"
        ]
    )

    _, result = generate_analysis(
        technologies,
        important_files,
        developer
    )

    for technology in result[
        "analyzed_technologies"
    ]:

        assert technology[
            "repository_priority_score"
        ] == technology[
            "personalized_priority_score"
        ]

        assert not technology[
            "role_adjustment_applied"
        ]

    print("[PASS] General developer priority preservation")


# ==========================================
# Test Neutral Fallback
# ==========================================

def test_neutral_fallback():

    technologies, important_files = (
        create_synthetic_profiles()
    )

    technologies["technologies"].append({

        "name": "CustomAnalyticsEngine",

        "category": "Custom Technology",

        "source_files": [],

        "source_types": ["dependency_file"],

        "evidence_count": 1
    })

    developer = DeveloperProfile(
        target_role="data_analyst"
    )

    _, result = generate_analysis(
        technologies,
        important_files,
        developer
    )

    custom = next(

        technology

        for technology in result[
            "analyzed_technologies"
        ]

        if technology["technology_name"]
        == "CustomAnalyticsEngine"
    )

    assert custom[
        "technology_role_relevance"
    ]["score"] == 50

    assert custom[
        "layer_role_relevance"
    ]["score"] == 50

    assert custom[
        "role_relevance_score"
    ] == 50.0

    assert not custom[
        "technology_role_relevance"
    ]["explicitly_mapped"]

    assert "CustomAnalyticsEngine" in result[
        "unmapped_technologies"
    ]

    print("[PASS] Unknown technology neutral fallback")


# ==========================================
# Test Skill Classification Preservation
# ==========================================

def test_skill_preservation():

    technologies, important_files = (
        create_synthetic_profiles()
    )

    developer = DeveloperProfile(

        target_role="ai_ml_engineer",

        known_technologies=[
            "Python",
            "fast api"
        ],

        unfamiliar_technologies=[
            "FastAPI",
            "Pytest"
        ]
    )

    _, result = generate_analysis(
        technologies,
        important_files,
        developer
    )

    assert result["validation"][
        "skill_preservation_valid"
    ]

    assert result["validation"][
        "action_preservation_valid"
    ]

    assert len(result["conflicting_skills"]) == 1

    assert len(result["matched_skills"]) == 1

    assert len(result["assessment_required"]) == 1

    assert len(result["prioritized_skill_gaps"]) == 1

    assert result["conflicting_skills"][0][
        "recommended_action"
    ] == "clarify_declaration"

    print("[PASS] Skill classification preservation")

    print("[PASS] Recommended action preservation")


# ==========================================
# Test All Roles Execution
# ==========================================

def test_all_roles_execution():

    technologies, important_files = (
        create_synthetic_profiles()
    )

    for role in DeveloperRole:

        developer = DeveloperProfile(

            target_role=role,

            known_technologies=["Python"],

            unfamiliar_technologies=["FastAPI"]
        )

        _, result = generate_analysis(
            technologies,
            important_files,
            developer
        )

        assert result["validation"]["is_valid"]

        assert result["target_role"] == role.value

        assert result["summary"][
            "total_analyzed_technologies"
        ] == 4

        print(
            f"[PASS] Role execution: {role.value}"
        )


# ==========================================
# Execute Tests
# ==========================================

if __name__ == "__main__":

    print("=" * 60)

    print("ROLE-BASED SKILL RELEVANCE TEST")

    print("=" * 60)

    test_actual_repository()

    test_supported_roles()

    test_role_personalization()

    test_general_developer()

    test_neutral_fallback()

    test_skill_preservation()

    test_all_roles_execution()

    print("\n" + "=" * 60)

    print(
        "ALL ROLE-BASED SKILL RELEVANCE TESTS PASSED"
    )

    print("=" * 60)
