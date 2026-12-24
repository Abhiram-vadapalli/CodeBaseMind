
import json

from backend.schemas.developer_profile import (
    DeveloperProfile
)

from backend.services.skill_gap_service import (
    analyze_repository_skill_gaps
)


REPOSITORY_ID = "repo_49e00ae59f8e4aa4bdad330ea64068d4"


# ==========================================
# Create Test Developer Profile
# ==========================================

def create_developer_profile():

    return DeveloperProfile(

        developer_name="Test Developer",

        experience_level="beginner",

        target_role="data_analyst",

        years_of_experience=0,

        known_technologies=[
            "python3",
            "pd",
            "np",
            "SQL"
        ],

        unfamiliar_technologies=[
            "Matplotlib",
            "Seaborn"
        ],

        learning_objectives=[
            "Understand repository architecture",
            "Learn data visualization",
            "Understand the data analysis workflow"
        ],

        available_days=7,

        hours_per_day=2,

        learning_preference="hands_on",

        assigned_task=(
            "Understand the existing data analysis "
            "notebooks and visualization workflow."
        )
    )


# ==========================================
# Execute Unified Skill Gap Analysis
# ==========================================

def test_skill_gap_service():

    developer = create_developer_profile()

    result = analyze_repository_skill_gaps(

        repository_id=REPOSITORY_ID,

        developer_profile=developer,

        refresh_profiles=False
    )

    print("\nANALYSIS INFORMATION")

    print(
        "Repository ID:",
        result["repository_id"]
    )

    print(
        "Analysis status:",
        result["status"]
    )

    print(
        "Input profile source:",
        result["input_profile_source"]
    )

    print(
        "Developer role:",
        result["developer_profile"]["target_role"]
    )

    print(
        "Total learning hours:",
        result["developer_profile"]["total_learning_hours"]
    )

    # ======================================
    # Test 1: Unified Service Execution
    # ======================================

    assert result["repository_id"] == REPOSITORY_ID

    assert result["validation"]["is_valid"]

    print("\n[PASS] Unified skill gap service execution")

    # ======================================
    # Test 2: Input Profile Consistency
    # ======================================

    profile_validation = result["validation"][
        "input_profile_validation"
    ]

    assert profile_validation["is_valid"]

    assert profile_validation[
        "repository_ids_valid"
    ]

    assert profile_validation[
        "technology_consistency_valid"
    ]

    assert profile_validation[
        "architecture_consistency_valid"
    ]

    print("[PASS] Repository profile consistency")

    # ======================================
    # Test 3: Skill Matching
    # ======================================

    matched_names = {

        technology["technology_name"]

        for technology in result["matched_skills"]
    }

    assert {
        "Python",
        "Pandas",
        "NumPy"
    }.issubset(matched_names)

    print("[PASS] Developer skill matching")

    # ======================================
    # Test 4: Confirmed Skill Gaps
    # ======================================

    gap_names = {

        technology["technology_name"]

        for technology in result[
            "prioritized_skill_gaps"
        ]
    }

    assert gap_names == {
        "Matplotlib",
        "Seaborn"
    }

    assert result["summary"][
        "total_confirmed_skill_gaps"
    ] == 2

    print("[PASS] Confirmed skill gap identification")

    # ======================================
    # Test 5: Role-Based Personalization
    # ======================================

    assert result["summary"][
        "role_adjustment_applied"
    ]

    for technology in result[
        "prioritized_skill_gaps"
    ]:

        base_score = technology[
            "repository_priority_score"
        ]

        role_score = technology[
            "role_relevance_score"
        ]

        expected_score = round(
            base_score * 0.70
            + role_score * 0.30,
            2
        )

        assert technology[
            "personalized_priority_score"
        ] == expected_score

    print("[PASS] Role-based priority calculation")

    # ======================================
    # Test 6: Skill Accounting
    # ======================================

    summary = result["summary"]

    total_classified = (

        summary["total_matched_skills"]

        + summary["total_confirmed_skill_gaps"]

        + summary["total_unreported_skills"]

        + summary[
            "total_conflicting_repository_skills"
        ]
    )

    assert total_classified == summary[
        "total_repository_technologies"
    ]

    print("[PASS] Skill accounting validation")

    # ======================================
    # Test 7: Learning Recommendations
    # ======================================

    recommendations = result[
        "learning_recommendations"
    ]

    assert len(recommendations) == summary[
        "total_repository_technologies"
    ]

    recommendation_keys = {

        recommendation["normalized_key"]

        for recommendation in recommendations
    }

    assert len(recommendation_keys) == len(
        recommendations
    )

    for recommendation in recommendations:

        if recommendation[
            "match_status"
        ] == "explicit_gap":

            assert recommendation[
                "recommended_action"
            ] == "learn"

        elif recommendation[
            "match_status"
        ] == "unreported":

            assert recommendation[
                "recommended_action"
            ] == "assess_first"

        elif recommendation[
            "match_status"
        ] == "matched":

            assert recommendation[
                "recommended_action"
            ] == "review_repository_usage"

        elif recommendation[
            "match_status"
        ] == "conflict":

            assert recommendation[
                "recommended_action"
            ] == "clarify_declaration"

    print("[PASS] Learning recommendation validation")

    # ======================================
    # Test 8: Developer Learning Budget
    # ======================================

    assert result["developer_profile"][
        "total_learning_hours"
    ] == 14

    assert result["developer_profile"][
        "learning_preference"
    ] == "hands_on"

    print("[PASS] Developer learning budget preservation")

    # ======================================
    # Test 9: JSON Serialization
    # ======================================

    serialized_result = json.dumps(
        result,
        indent=4,
        ensure_ascii=False,
        allow_nan=False
    )

    assert isinstance(
        serialized_result,
        str
    )

    print("[PASS] JSON serialization")

    # ======================================
    # Display Final Analysis Summary
    # ======================================

    print("\n" + "=" * 60)

    print("SKILL GAP ANALYSIS SUMMARY")

    print("=" * 60)

    for key, value in summary.items():

        print(f"{key}: {value}")

    # ======================================
    # Display Personalized Skill Gaps
    # ======================================

    print("\nPERSONALIZED SKILL GAPS")

    for technology in result[
        "prioritized_skill_gaps"
    ]:

        print("\nTechnology:", technology[
            "technology_name"
        ])

        print("Repository score:", technology[
            "repository_priority_score"
        ])

        print("Role relevance:", technology[
            "role_relevance_score"
        ])

        print("Personalized score:", technology[
            "personalized_priority_score"
        ])

        print("Priority:", technology[
            "personalized_priority"
        ])

        print("Recommendation:", technology[
            "personalized_learning_recommendation"
        ])

    # ======================================
    # Display Learning Recommendations
    # ======================================

    print("\nLEARNING RECOMMENDATIONS")

    for recommendation in recommendations:

        print(

            recommendation["recommendation_order"],

            recommendation["technology_name"],

            "|",

            recommendation["recommended_action"],

            "|",

            recommendation["personalized_priority"]
        )

    # ======================================
    # Display Warnings
    # ======================================

    print("\nANALYSIS WARNINGS")

    if result["warnings"]:

        for warning in result["warnings"]:

            print("-", warning)

    else:

        print("No warnings.")

    return result


# ==========================================
# Execute Test
# ==========================================

if __name__ == "__main__":

    print("=" * 60)

    print("UNIFIED SKILL GAP ANALYSIS SERVICE TEST")

    print("=" * 60)

    test_skill_gap_service()

    print("\n" + "=" * 60)

    print("ALL UNIFIED SKILL GAP SERVICE TESTS PASSED")

    print("=" * 60)
