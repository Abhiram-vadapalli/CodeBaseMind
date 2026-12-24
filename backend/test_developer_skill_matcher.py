
from backend.schemas.developer_profile import (
    DeveloperProfile
)

from backend.services.technology_detection_service import (
    get_repository_technology_profile
)

from backend.analysis.developer_skill_matcher import (
    analyze_developer_skill_matches
)


REPOSITORY_ID = "repo_49e00ae59f8e4aa4bdad330ea64068d4"


# ==========================================
# Create Synthetic Technology Profile
# ==========================================

def create_synthetic_profile():

    technologies = [

        ("Python", "Programming Language"),

        ("Pandas", "Data Science"),

        ("NumPy", "Data Science"),

        ("Matplotlib", "Visualization"),

        ("Seaborn", "Visualization")
    ]

    return {

        "repository_id": "synthetic_test",

        "status": "completed",

        "technologies": [

            {

                "name": name,

                "category": category,

                "categories": [category],

                "source_files": ["analysis.py"],

                "source_types": ["source_import"],

                "evidence_count": 1
            }

            for name, category in technologies
        ],

        "warnings": []
    }


# ==========================================
# Test Actual Repository
# ==========================================

def test_actual_repository():

    technology_profile = (
        get_repository_technology_profile(
            REPOSITORY_ID
        )
    )

    developer = DeveloperProfile(

        developer_name="Test Developer",

        experience_level="beginner",

        target_role="data_analyst",

        known_technologies=[
            "python3",
            "pd",
            "np",
            "SQL"
        ],

        unfamiliar_technologies=[
            "matplotlib"
        ]
    )

    result = analyze_developer_skill_matches(

        technology_profile,

        developer
    )

    print("\nACTUAL REPOSITORY SUMMARY")

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    assert result["validation"]["is_valid"]

    print("\n[PASS] Actual repository skill matching")

    matched_names = {

        skill["technology_name"]

        for skill in result["matched_skills"]
    }

    assert {
        "Python",
        "Pandas",
        "NumPy"
    }.issubset(matched_names)

    print("[PASS] Repository alias-based matching")

    explicit_gaps = {

        skill["technology_name"]

        for skill in result["explicit_skill_gaps"]
    }

    assert "Matplotlib" in explicit_gaps

    print("[PASS] Explicit skill gap detection")

    print("\nTECHNOLOGY MATCHES")

    for technology in result[
        "technology_matches"
    ]:

        print(
            technology["technology_name"],
            "->",
            technology["match_status"]
        )

    print("\nCATEGORY COVERAGE")

    for category in result[
        "category_skill_coverage"
    ]:

        print(

            category["category"],

            "->",

            category["skill_coverage_percentage"],

            "%"
        )


# ==========================================
# Test Synthetic Skill Matching
# ==========================================

def test_synthetic_matching():

    profile = create_synthetic_profile()

    developer = DeveloperProfile(

        developer_name="Synthetic Developer",

        known_technologies=[
            "python3",
            "pd",
            "np",
            "SQL"
        ],

        unfamiliar_technologies=[
            "matplotlib"
        ]
    )

    result = analyze_developer_skill_matches(

        profile,

        developer
    )

    summary = result["summary"]

    assert summary[
        "total_repository_technologies"
    ] == 5

    assert summary[
        "total_matched_skills"
    ] == 3

    assert summary[
        "total_explicit_skill_gaps"
    ] == 1

    assert summary[
        "total_unreported_skills"
    ] == 1

    assert summary[
        "total_additional_skills"
    ] == 1

    assert summary[
        "skill_coverage_percentage"
    ] == 60.0

    assert result["validation"]["is_valid"]

    print("\n[PASS] Synthetic skill classification")

    print("[PASS] Additional skill identification")

    print("[PASS] Skill coverage calculation")

    assert result["unreported_skills"][0][
        "technology_name"
    ] == "Seaborn"

    assert not result["unreported_skills"][0][
        "requires_learning"
    ]

    assert result["unreported_skills"][0][
        "requires_assessment"
    ]

    print("[PASS] Unreported skill distinction")


# ==========================================
# Test Alias Declaration Conflicts
# ==========================================

def test_alias_conflicts():

    profile = create_synthetic_profile()

    developer = DeveloperProfile(

        known_technologies=[
            "python3",
            "pd"
        ],

        unfamiliar_technologies=[
            "Python",
            "Pandas"
        ]
    )

    result = analyze_developer_skill_matches(

        profile,

        developer
    )

    assert result["summary"][
        "total_conflicting_repository_skills"
    ] == 2

    assert result["summary"][
        "total_matched_skills"
    ] == 0

    assert result["validation"][
        "has_declaration_conflicts"
    ]

    assert result["validation"]["is_valid"]

    print("[PASS] Alias declaration conflict detection")


# ==========================================
# Test Duplicate Repository Technologies
# ==========================================

def test_duplicate_repository_technologies():

    profile = create_synthetic_profile()

    profile["technologies"].append({

        "name": "python3",

        "category": "Programming Language",

        "source_files": ["main.py"],

        "source_types": ["source_language"],

        "evidence_count": 1
    })

    developer = DeveloperProfile(

        known_technologies=["Python"]
    )

    result = analyze_developer_skill_matches(

        profile,

        developer
    )

    assert result["summary"][
        "total_repository_technologies"
    ] == 5

    assert result["summary"][
        "total_matched_skills"
    ] == 1

    python_skill = result["matched_skills"][0]

    assert python_skill[
        "source_file_count"
    ] == 2

    assert python_skill[
        "evidence_count"
    ] == 2

    print("[PASS] Repository technology deduplication")


# ==========================================
# Test Empty Developer Skills
# ==========================================

def test_empty_developer_skills():

    profile = create_synthetic_profile()

    developer = DeveloperProfile(

        known_technologies=[],

        unfamiliar_technologies=[]
    )

    result = analyze_developer_skill_matches(

        profile,

        developer
    )

    assert result["summary"][
        "total_unreported_skills"
    ] == 5

    assert result["summary"][
        "total_explicit_skill_gaps"
    ] == 0

    assert result["summary"][
        "skill_coverage_percentage"
    ] == 0.0

    print("[PASS] Empty developer skill handling")


# ==========================================
# Test Empty Repository Technologies
# ==========================================

def test_empty_repository():

    profile = {

        "repository_id": "empty_test",

        "status": "completed",

        "technologies": []
    }

    developer = DeveloperProfile(

        known_technologies=["Python"]
    )

    result = analyze_developer_skill_matches(

        profile,

        developer
    )

    assert result["summary"][
        "total_repository_technologies"
    ] == 0

    assert result["summary"][
        "skill_coverage_percentage"
    ] is None

    assert result["validation"]["is_valid"]

    print("[PASS] Empty repository technology handling")


# ==========================================
# Execute Tests
# ==========================================

if __name__ == "__main__":

    print("=" * 60)

    print("DEVELOPER SKILL MATCHING TEST")

    print("=" * 60)

    test_actual_repository()

    test_synthetic_matching()

    test_alias_conflicts()

    test_duplicate_repository_technologies()

    test_empty_developer_skills()

    test_empty_repository()

    print("\n" + "=" * 60)

    print(
        "ALL DEVELOPER SKILL MATCHING TESTS PASSED"
    )

    print("=" * 60)
