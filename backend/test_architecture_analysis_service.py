
import json

from backend.services.architecture_analysis_service import (
    analyze_repository_architecture,
    get_repository_architecture_profile,
    ARCHITECTURE_PROFILE_DIR
)


REPOSITORY_ID = "repo_49e00ae59f8e4aa4bdad330ea64068d4"


def test_architecture_analysis_service():

    print("=" * 60)
    print("UNIFIED ARCHITECTURE ANALYSIS TEST")
    print("=" * 60)

    # ======================================
    # Generate Architecture Profile
    # ======================================

    print("\nGenerating architecture profile...")

    profile = analyze_repository_architecture(
        repository_id=REPOSITORY_ID,
        refresh_technology=True
    )

    summary = profile["summary"]

    print("\nRepository ID:", profile["repository_id"])
    print("Analysis status:", profile["status"])
    print("Generated at:", profile["generated_at"])

    # ======================================
    # Architecture Summary
    # ======================================

    print("\nARCHITECTURE SUMMARY")

    for key, value in summary.items():

        print(f"{key}: {value}")

    # ======================================
    # Technology Stack
    # ======================================

    print("\nTECHNOLOGY STACK")

    for category, technologies in profile[
        "technology_stack"
    ].items():

        print(f"{category}: {', '.join(technologies)}")

    # ======================================
    # Architecture Patterns
    # ======================================

    print("\nARCHITECTURE PATTERNS")

    patterns = profile["architecture_patterns"]

    print(
        "Primary architecture:",
        patterns["primary_architecture"]
    )

    for pattern in patterns["architecture_patterns"]:

        print(
            f"- {pattern['name']} | "
            f"Match score: {pattern['match_score']}"
        )

    # ======================================
    # Application Layers
    # ======================================

    print("\nAPPLICATION LAYERS")

    for layer in profile[
        "application_layers"
    ]["application_layers"]:

        print(f"\n{layer['name']}")

        print("Total files:", layer["total_files"])

        print(
            "Responsibility:",
            layer["responsibility"]
        )

        for file in layer["files"]:

            print(f"  - {file['file_path']}")

    # ======================================
    # Entry Points
    # ======================================

    print("\nAPPLICATION ENTRY POINTS")

    for entry in profile[
        "entry_points"
    ]["entry_points"]:

        print(
            f"- {entry['file_path']} | "
            f"{entry['entry_type']}"
        )

    print("\nDEVELOPER READING POINTS")

    for entry in profile[
        "entry_points"
    ]["reading_points"]:

        print(
            f"- {entry['file_path']} | "
            f"{entry['entry_type']}"
        )

    # ======================================
    # Component Relationships
    # ======================================

    print("\nCOMPONENT RELATIONSHIPS")

    relationships = profile[
        "component_relationships"
    ]

    print(json.dumps(
        relationships["summary"],
        indent=4
    ))

    # ======================================
    # Warnings
    # ======================================

    print("\nANALYSIS WARNINGS")

    for warning in profile["warnings"]:

        print("-", warning)

    # ======================================
    # Basic Validation
    # ======================================

    assert profile["repository_id"] == REPOSITORY_ID

    assert profile["status"] in {
        "completed",
        "partial"
    }

    assert summary["total_files"] > 0

    print("\n[PASS] Repository structure analysis")

    assert summary["primary_language"] == "Python"

    assert summary["total_technologies"] > 0

    detected_technologies = {
        technology
        for technologies in profile[
            "technology_stack"
        ].values()
        for technology in technologies
    }

    expected_technologies = {
        "Python",
        "Pandas",
        "NumPy",
        "Matplotlib",
        "Seaborn"
    }

    assert expected_technologies.issubset(
        detected_technologies
    )

    print("[PASS] Technology profile integration")

    detected_patterns = {
        pattern["name"]
        for pattern in patterns[
            "architecture_patterns"
        ]
    }

    assert "Data Science Project" in detected_patterns

    assert "Notebook-Based Project" in detected_patterns

    print("[PASS] Architecture pattern detection")

    detected_layers = {
        layer["layer_id"]
        for layer in profile[
            "application_layers"
        ]["application_layers"]
    }

    assert "notebook" in detected_layers

    assert "data" in detected_layers

    print("[PASS] Application layer identification")

    reading_points = profile[
        "entry_points"
    ]["reading_points"]

    assert any(
        entry["entry_type"] == "notebook"
        for entry in reading_points
    )

    print("[PASS] Developer reading point detection")

    assert isinstance(
        relationships["module_relationships"],
        list
    )

    assert isinstance(
        relationships["layer_relationships"],
        list
    )

    assert summary["total_modules"] >= 2

    print("[PASS] Component relationship integration")

    # ======================================
    # Verify Saved Architecture Profile
    # ======================================

    profile_path = (
        ARCHITECTURE_PROFILE_DIR
        / f"{REPOSITORY_ID}.json"
    )

    assert profile_path.is_file()

    print("[PASS] Architecture profile storage")

    saved_profile = (
        get_repository_architecture_profile(
            REPOSITORY_ID
        )
    )

    assert saved_profile == profile

    print("[PASS] Architecture profile retrieval")

    print("\nSaved profile location:")
    print(profile_path)

    print("\n" + "=" * 60)

    print(
        "ALL ARCHITECTURE ANALYSIS TESTS PASSED"
    )

    print("=" * 60)


if __name__ == "__main__":

    test_architecture_analysis_service()
