
import json

from pathlib import Path

from backend.config import STORAGE_DIR

from backend.services.technology_detection_service import (
    detect_repository_technologies,
    get_repository_technology_profile
)


REPOSITORY_ID = "repo_49e00ae59f8e4aa4bdad330ea64068d4"


def test_technology_detection_service():

    print("=" * 70)
    print("UNIFIED TECHNOLOGY DETECTION TEST")
    print("=" * 70)

    # ==========================================
    # Generate Technology Profile
    # ==========================================

    result = detect_repository_technologies(
        REPOSITORY_ID
    )

    print("\nRepository ID:")

    print(result["repository_id"])

    print("\nAnalysis Status:")

    print(result["status"])

    # ==========================================
    # Display Summary
    # ==========================================

    print("\nTECHNOLOGY PROFILE SUMMARY")

    print("-" * 50)

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    # ==========================================
    # Language Distribution
    # ==========================================

    print("\nLANGUAGE DISTRIBUTION")

    print("-" * 50)

    for language in result["language_distribution"]:

        print(
            f"{language['language']} | "
            f"Files: {language['file_count']} | "
            f"Percentage: {language['percentage']}%"
        )

    # ==========================================
    # Technology Stack
    # ==========================================

    print("\nDETECTED TECHNOLOGY STACK")

    print("-" * 50)

    for category, technologies in (
        result["technology_stack"].items()
    ):

        print(f"\n{category}:")

        for technology in technologies:

            print(f"  - {technology}")

    # ==========================================
    # Technology Evidence
    # ==========================================

    print("\nTECHNOLOGY EVIDENCE")

    print("-" * 50)

    for technology in result["technologies"]:

        print(f"\nTechnology: {technology['name']}")

        print(
            f"Category: {technology['category']}"
        )

        print(
            f"Evidence count: "
            f"{technology['evidence_count']}"
        )

        print(
            f"Evidence strength: "
            f"{technology['evidence_strength']}"
        )

        print("Supporting files:")

        for source_file in technology["source_files"]:

            print(f"  - {source_file}")

    # ==========================================
    # Unknown Packages
    # ==========================================

    print("\nUNKNOWN PACKAGES")

    print("-" * 50)

    if result["unknown_packages"]:

        for package in result["unknown_packages"]:

            print(
                f"- {package['package_name']} "
                f"({package['ecosystem']})"
            )

    else:

        print("No unknown packages detected.")

    # ==========================================
    # Analysis Warnings
    # ==========================================

    print("\nANALYSIS WARNINGS")

    print("-" * 50)

    if result["warnings"]:

        for warning in result["warnings"]:

            print(f"- {warning}")

    else:

        print("No analysis warnings.")

    # ==========================================
    # Validate Technology Profile
    # ==========================================

    print("\nVALIDATION")

    print("-" * 50)

    assert result["repository_id"] == REPOSITORY_ID

    print("[PASS] Repository identification")

    assert result["summary"]["total_files_scanned"] > 0

    print("[PASS] Repository file scanning")

    detected_names = {
        technology["name"]
        for technology in result["technologies"]
    }

    expected_technologies = {
        "Python",
        "Pandas",
        "NumPy",
        "Matplotlib",
        "Seaborn"
    }

    missing_technologies = (
        expected_technologies - detected_names
    )

    assert not missing_technologies, (
        f"Missing expected technologies: "
        f"{missing_technologies}"
    )

    print("[PASS] Expected technology detection")

    assert len(detected_names) == len(
        result["technologies"]
    )

    print("[PASS] Technology deduplication")

    assert all(
        technology["evidence_count"] > 0
        for technology in result["technologies"]
    )

    print("[PASS] Technology evidence tracking")

    # ==========================================
    # Validate Saved Profile
    # ==========================================

    profile_path = (
        Path(STORAGE_DIR)
        / "technology_profiles"
        / f"{REPOSITORY_ID}.json"
    )

    assert profile_path.is_file()

    print("[PASS] Technology profile persistence")

    # ==========================================
    # Validate Profile Retrieval
    # ==========================================

    saved_profile = get_repository_technology_profile(
        REPOSITORY_ID
    )

    assert saved_profile == result

    print("[PASS] Saved profile retrieval")

    # ==========================================
    # Final Output
    # ==========================================

    print("\nSaved technology profile:")

    print(profile_path)

    print("\n" + "=" * 70)

    print("ALL TECHNOLOGY DETECTION TESTS PASSED")

    print("=" * 70)


if __name__ == "__main__":

    test_technology_detection_service()
