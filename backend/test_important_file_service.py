
from backend.services.important_file_service import (
    identify_important_files,
    get_repository_important_file_profile,
    get_files_by_priority,
    IMPORTANT_FILE_PROFILE_DIR
)


REPOSITORY_ID = "repo_49e00ae59f8e4aa4bdad330ea64068d4"


def test_important_file_service():

    print("=" * 60)
    print("IMPORTANT FILE IDENTIFICATION SERVICE TEST")
    print("=" * 60)

    # ======================================
    # Generate Important File Profile
    # ======================================

    print("\nGenerating important file profile...")

    profile = identify_important_files(
        repository_id=REPOSITORY_ID,
        refresh_architecture=False
    )

    summary = profile["summary"]

    print("\nRepository ID:", profile["repository_id"])
    print("Status:", profile["status"])
    print("Generated at:", profile["generated_at"])

    print(
        "Architecture source:",
        profile["architecture_profile_source"]
    )

    # ======================================
    # Print Summary
    # ======================================

    print("\nIMPORTANT FILE SUMMARY")

    for key, value in summary.items():

        print(f"{key}: {value}")

    # ======================================
    # Priority Distribution
    # ======================================

    print("\nPRIORITY DISTRIBUTION")

    for priority, count in profile[
        "priority_distribution"
    ].items():

        print(f"{priority}: {count}")

    # ======================================
    # Print File Recommendations
    # ======================================

    print("\nFILE RECOMMENDATIONS")

    for file in profile["recommendations"]:

        print("\n" + "-" * 50)

        print(
            "Recommendation order:",
            file["recommendation_order"]
        )

        print("File:", file["file_path"])
        print("Priority:", file["priority"])
        print("Layer:", file["layer_id"])

        print(
            "Importance score:",
            file["importance_score"]
        )

        print(
            "Estimated review time:",
            file["estimated_review_minutes"],
            "minutes"
        )

        print(
            "Priority reason:",
            file["priority_reason"]
        )

        print("\nLearning objectives:")

        for objective in file["learning_objectives"]:

            print("  -", objective)

    # ======================================
    # Basic Profile Validation
    # ======================================

    assert profile["repository_id"] == REPOSITORY_ID

    assert profile["status"] in {
        "completed",
        "partial"
    }

    assert summary["total_ranked_files"] > 0

    print("\n[PASS] Important file profile generation")

    # ======================================
    # Validate File Accounting
    # ======================================

    assert (
        summary["total_ranked_files"]
        + summary["total_excluded_files"]
        == summary["total_repository_files"]
    )

    assert len(
        profile["recommendations"]
    ) == summary["total_ranked_files"]

    print("[PASS] Repository file accounting")

    # ======================================
    # Validate Priority Distribution
    # ======================================

    assert sum(
        profile["priority_distribution"].values()
    ) == summary["total_ranked_files"]

    for priority, files in profile[
        "grouped_files"
    ].items():

        assert len(files) == profile[
            "priority_distribution"
        ][priority]

        assert all(
            file["priority"] == priority
            for file in files
        )

    print("[PASS] Priority distribution")

    # ======================================
    # Validate Review Time
    # ======================================

    total_minutes = sum(
        file["estimated_review_minutes"]
        for file in profile["recommendations"]
    )

    core_minutes = sum(
        file["estimated_review_minutes"]
        for file in profile["recommendations"]
        if file["priority"] in {
            "essential",
            "recommended"
        }
    )

    assert summary[
        "estimated_total_review_minutes"
    ] == total_minutes

    assert summary[
        "estimated_core_review_minutes"
    ] == core_minutes

    assert summary[
        "estimated_total_review_hours"
    ] == round(total_minutes / 60, 2)

    print("[PASS] Review time calculations")

    # ======================================
    # Validate Learning Objectives
    # ======================================

    assert all(
        file["learning_objectives"]
        and file["priority_reason"]
        for file in profile["recommendations"]
    )

    print("[PASS] Learning objectives and explanations")

    # ======================================
    # Verify Persistent Storage
    # ======================================

    profile_path = (
        IMPORTANT_FILE_PROFILE_DIR
        / f"{REPOSITORY_ID}.json"
    )

    assert profile_path.is_file()

    print("[PASS] Important file profile storage")

    # ======================================
    # Retrieve Saved Profile
    # ======================================

    saved_profile = (
        get_repository_important_file_profile(
            REPOSITORY_ID
        )
    )

    assert saved_profile == profile

    print("[PASS] Saved profile retrieval")

    # ======================================
    # Retrieve Files by Priority
    # ======================================

    for priority in [
        "essential",
        "recommended",
        "supporting",
        "optional"
    ]:

        result = get_files_by_priority(
            repository_id=REPOSITORY_ID,
            priority=priority,
            limit=20
        )

        assert result["priority"] == priority

        assert result["total_matching_files"] == (
            profile["priority_distribution"][priority]
        )

        assert result["returned_files"] == len(
            result["files"]
        )

        assert result["returned_files"] == min(
            result["total_matching_files"],
            20
        )

        assert all(
            file["priority"] == priority
            for file in result["files"]
        )

        print(
            f"[PASS] {priority.capitalize()} "
            "file retrieval"
        )

    # ======================================
    # Validate Retrieval Limit
    # ======================================

    limited_result = get_files_by_priority(
        repository_id=REPOSITORY_ID,
        priority="essential",
        limit=1
    )

    assert limited_result["returned_files"] <= 1

    print("[PASS] Priority retrieval limit")

    # ======================================
    # Validate Invalid Priority
    # ======================================

    try:

        get_files_by_priority(
            repository_id=REPOSITORY_ID,
            priority="invalid"
        )

    except ValueError:

        print("[PASS] Invalid priority validation")

    else:

        raise AssertionError(
            "Invalid priority was accepted."
        )

    # ======================================
    # Validate Invalid Repository ID
    # ======================================

    try:

        get_repository_important_file_profile(
            "invalid_repository"
        )

    except ValueError:

        print("[PASS] Invalid repository ID validation")

    else:

        raise AssertionError(
            "Invalid repository ID was accepted."
        )

    # ======================================
    # Print Warnings
    # ======================================

    print("\nANALYSIS WARNINGS")

    for warning in profile["warnings"]:

        print("-", warning)

    print("\nSaved profile location:")
    print(profile_path)

    print("\n" + "=" * 60)

    print("ALL IMPORTANT FILE SERVICE TESTS PASSED")

    print("=" * 60)


if __name__ == "__main__":

    test_important_file_service()
