
from backend.schemas.developer_profile import (
    DeveloperProfile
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
    classify_skill_gap_priorities,
    classify_priority
)


REPOSITORY_ID = "repo_49e00ae59f8e4aa4bdad330ea64068d4"


# ==========================================
# Test Actual Repository
# ==========================================

def test_actual_repository():

    technology_profile = (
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

    matches = analyze_developer_skill_matches(
        technology_profile,
        developer
    )

    result = classify_skill_gap_priorities(
        matches,
        important_files
    )

    assert result["validation"]["is_valid"]

    print("[PASS] Actual repository priority classification")

    assert result["summary"][
        "total_confirmed_skill_gaps"
    ] == 2

    print("[PASS] Confirmed skill gap accounting")

    assert all(
        0 <= technology["priority_score"] <= 100
        for technology in result["scored_technologies"]
    )

    print("[PASS] Priority score range validation")

    print("\nACTUAL REPOSITORY SUMMARY")

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    print("\nPRIORITIZED SKILL GAPS")

    for technology in result[
        "prioritized_skill_gaps"
    ]:

        print(
            technology["technology_name"],
            "| Score:",
            technology["priority_score"],
            "| Priority:",
            technology["priority"],
            "| Action:",
            technology["recommended_action"]
        )


# ==========================================
# Create Synthetic Profiles
# ==========================================

def create_synthetic_profiles():

    technology_profile = {
        "repository_id": "synthetic_test",

        "status": "completed",

        "technologies": [
            {
                "name": "FastAPI",
                "category": "Backend Framework",
                "source_files": ["main.py"],
                "source_types": [
                    "dependency_file",
                    "source_import"
                ],
                "evidence_count": 2
            },
            {
                "name": "Pytest",
                "category": "Testing",
                "source_files": ["test_main.py"],
                "source_types": ["source_import"],
                "evidence_count": 1
            },
            {
                "name": "Python",
                "category": "Programming Language",
                "source_files": [
                    "main.py",
                    "test_main.py"
                ],
                "source_types": ["source_language"],
                "evidence_count": 2
            },
            {
                "name": "Docker",
                "category": "Infrastructure",
                "source_files": ["Dockerfile"],
                "source_types": ["configuration_file"],
                "evidence_count": 1
            }
        ]
    }

    important_file_profile = {
        "repository_id": "synthetic_test",

        "summary": {
            "dependency_graph_available": True
        },

        "recommendations": [
            {
                "file_path": "main.py",
                "importance_score": 100,
                "priority": "essential",
                "layer_id": "api",
                "incoming_dependencies": 5,
                "technologies": [
                    "FastAPI",
                    "Python"
                ]
            },
            {
                "file_path": "test_main.py",
                "importance_score": 20,
                "priority": "supporting",
                "layer_id": "testing",
                "incoming_dependencies": 0,
                "technologies": [
                    "Pytest",
                    "Python"
                ]
            }
        ]
    }

    return technology_profile, important_file_profile


# ==========================================
# Test Synthetic Priority Classification
# ==========================================

def test_synthetic_priorities():

    technologies, important_files = (
        create_synthetic_profiles()
    )

    developer = DeveloperProfile(
        known_technologies=["Python"],

        unfamiliar_technologies=[
            "FastAPI",
            "Pytest"
        ]
    )

    matches = analyze_developer_skill_matches(
        technologies,
        developer
    )

    result = classify_skill_gap_priorities(
        matches,
        important_files
    )

    gaps = result["prioritized_skill_gaps"]

    assert len(gaps) == 2

    assert gaps[0]["technology_name"] == "FastAPI"

    assert gaps[0]["priority_score"] == 90.0

    assert gaps[0]["priority"] == "critical"

    print("[PASS] Critical skill gap classification")

    assert gaps[1]["technology_name"] == "Pytest"

    assert gaps[1]["priority_score"] == 34.5

    assert gaps[1]["priority"] == "low"

    print("[PASS] Low priority skill gap classification")

    assert result["summary"][
        "highest_priority_skill_gap"
    ] == "FastAPI"

    print("[PASS] Skill gap priority sorting")

    assert len(result["matched_skills"]) == 1

    assert result["matched_skills"][0][
        "recommended_action"
    ] == "review_repository_usage"

    print("[PASS] Known skill handling")

    assert len(result["assessment_required"]) == 1

    docker = result["assessment_required"][0]

    assert docker["technology_name"] == "Docker"

    assert docker[
        "recommended_action"
    ] == "assess_first"

    assert docker["total_associated_files"] == 0

    assert docker["warnings"]

    print("[PASS] Unreported skill assessment")

    print("[PASS] Missing file evidence handling")


# ==========================================
# Test Priority Boundaries
# ==========================================

def test_priority_boundaries():

    cases = [
        (0, "low"),
        (34.99, "low"),
        (35, "medium"),
        (59.99, "medium"),
        (60, "high"),
        (79.99, "high"),
        (80, "critical"),
        (100, "critical")
    ]

    for score, expected in cases:

        assert classify_priority(score) == expected

    print("[PASS] Priority classification boundaries")


# ==========================================
# Test Conflicting Skill Declarations
# ==========================================

def test_conflicting_skills():

    technologies, important_files = (
        create_synthetic_profiles()
    )

    developer = DeveloperProfile(
        known_technologies=["fast api"],

        unfamiliar_technologies=["FastAPI"]
    )

    matches = analyze_developer_skill_matches(
        technologies,
        developer
    )

    result = classify_skill_gap_priorities(
        matches,
        important_files
    )

    assert len(result["conflicting_skills"]) == 1

    assert result["conflicting_skills"][0][
        "recommended_action"
    ] == "clarify_declaration"

    assert not result["prioritized_skill_gaps"]

    print("[PASS] Conflicting skill handling")


# ==========================================
# Test Repository Mismatch
# ==========================================

def test_repository_mismatch():

    technologies, important_files = (
        create_synthetic_profiles()
    )

    matches = analyze_developer_skill_matches(
        technologies,
        DeveloperProfile()
    )

    important_files["repository_id"] = (
        "different_repository"
    )

    try:

        classify_skill_gap_priorities(
            matches,
            important_files
        )

    except ValueError:

        print("[PASS] Repository mismatch rejection")

    else:

        raise AssertionError(
            "Mismatched repository profiles were accepted."
        )


# ==========================================
# Execute Tests
# ==========================================

if __name__ == "__main__":

    print("=" * 60)

    print("SKILL GAP PRIORITY CLASSIFICATION TEST")

    print("=" * 60)

    test_actual_repository()

    test_synthetic_priorities()

    test_priority_boundaries()

    test_conflicting_skills()

    test_repository_mismatch()

    print("\n" + "=" * 60)

    print(
        "ALL SKILL GAP PRIORITY CLASSIFICATION TESTS PASSED"
    )

    print("=" * 60)
