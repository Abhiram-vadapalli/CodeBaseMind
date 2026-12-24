
from backend.services.dependency_learning_service import (
    LEARNING_ORDER_PROFILE_DIR,
    generate_repository_learning_order,
    get_repository_learning_order,
    get_repository_learning_stage
)

from backend.services.important_file_service import (
    get_repository_important_file_profile
)


REPOSITORY_ID = "repo_49e00ae59f8e4aa4bdad330ea64068d4"


# ==========================================
# Test Unified Learning Order Service
# ==========================================

def test_dependency_learning_service():

    # ======================================
    # Step 1: Generate Learning Order
    # ======================================

    profile = generate_repository_learning_order(
        repository_id=REPOSITORY_ID,
        max_stage_minutes=120,
        refresh_profiles=False
    )

    summary = profile["summary"]

    print("\nLEARNING ORDER SUMMARY")

    for key, value in summary.items():

        print(f"{key}: {value}")

    assert profile["repository_id"] == REPOSITORY_ID

    assert profile["status"] in {
        "completed",
        "partial"
    }

    assert profile["validation"]["is_valid"]

    assert summary["total_learning_files"] > 0

    print("\n[PASS] Unified learning order generation")

    # ======================================
    # Step 2: Validate Input Profiles
    # ======================================

    assert profile["validation"][
        "profile_consistency_valid"
    ]

    print("[PASS] Input profile consistency")

    # ======================================
    # Step 3: Validate File Preservation
    # ======================================

    important_files = (
        get_repository_important_file_profile(
            REPOSITORY_ID
        )
    )

    expected_files = [
        file["file_path"]
        for file in important_files["recommendations"]
    ]

    actual_files = [
        file["file_path"]
        for file in profile["file_learning_sequence"]
    ]

    assert set(expected_files) == set(actual_files)

    assert len(expected_files) == len(actual_files)

    assert len(actual_files) == len(set(actual_files))

    assert profile["validation"][
        "file_preservation_valid"
    ]

    print("[PASS] File preservation without duplicates")

    # ======================================
    # Step 4: Validate Condensed Graph
    # ======================================

    assert summary["condensed_graph_is_acyclic"]

    assert sum(
        group["total_files"]
        for group in profile["ordered_learning_groups"]
    ) == summary["total_learning_files"]

    print("[PASS] Condensed graph validation")

    # ======================================
    # Step 5: Validate Dependency Order
    # ======================================

    assert summary["dependency_order_valid"]

    dependency_validation = profile["validation"][
        "dependency_order_validation"
    ]

    assert dependency_validation["is_valid"]

    assert dependency_validation[
        "total_dependency_violations"
    ] == 0

    print("[PASS] Dependency order validation")

    # ======================================
    # Step 6: Validate Learning Stages
    # ======================================

    stages = profile["learning_stages"]

    assert len(stages) == summary[
        "total_learning_stages"
    ]

    assert len(stages) > 0

    staged_files = [
        file_path
        for stage in stages
        for file_path in stage["file_paths"]
    ]

    assert staged_files == actual_files

    assert profile["validation"][
        "learning_stage_validation"
    ]["is_valid"]

    for stage in stages:

        assert stage["learning_objectives"]

        assert stage["completion_criteria"]

    print("[PASS] Learning stage generation")

    # ======================================
    # Step 7: Validate Review Time
    # ======================================

    expected_minutes = sum(
        file["estimated_review_minutes"]
        for file in important_files["recommendations"]
    )

    file_minutes = sum(
        file["estimated_review_minutes"]
        for file in profile["file_learning_sequence"]
    )

    group_minutes = sum(
        group["estimated_review_minutes"]
        for group in profile["ordered_learning_groups"]
    )

    stage_minutes = sum(
        stage["estimated_review_minutes"]
        for stage in stages
    )

    assert (
        expected_minutes
        == file_minutes
        == group_minutes
        == stage_minutes
        == summary["estimated_total_review_minutes"]
    )

    assert profile["validation"]["review_time_valid"]

    print("[PASS] Review time consistency")

    # ======================================
    # Step 8: Validate JSON Persistence
    # ======================================

    profile_path = (
        LEARNING_ORDER_PROFILE_DIR
        / f"{REPOSITORY_ID}.json"
    )

    assert profile_path.is_file()

    saved_profile = get_repository_learning_order(
        REPOSITORY_ID
    )

    assert saved_profile == profile

    print("[PASS] Learning order profile persistence")

    print("\nSaved profile:", profile_path)

    # ======================================
    # Step 9: Retrieve Individual Stage
    # ======================================

    stage_result = get_repository_learning_stage(
        repository_id=REPOSITORY_ID,
        stage_number=1
    )

    assert stage_result["repository_id"] == REPOSITORY_ID

    assert stage_result["stage"] == stages[0]

    assert stage_result["total_learning_stages"] == len(
        stages
    )

    print("[PASS] Individual learning stage retrieval")

    # ======================================
    # Step 10: Print Learning Sequence
    # ======================================

    print("\n" + "=" * 60)

    print("RECOMMENDED FILE LEARNING SEQUENCE")

    print("=" * 60)

    for file in profile["file_learning_sequence"]:

        print(
            f"{file['learning_position']}. "
            f"{file['file_path']} | "
            f"{file['priority']} | "
            f"{file['estimated_review_minutes']} min"
        )

    # ======================================
    # Step 11: Print Learning Stages
    # ======================================

    print("\n" + "=" * 60)

    print("STRUCTURED LEARNING STAGES")

    print("=" * 60)

    for stage in stages:

        print("\n" + "-" * 50)

        print(
            f"Stage {stage['stage_number']}: "
            f"{stage['stage_name']}"
        )

        print(
            "Estimated review time:",
            stage["estimated_review_minutes"],
            "minutes"
        )

        print(
            "Prerequisite stages:",
            stage["prerequisite_stages"]
        )

        print("\nFiles:")

        for file_path in stage["file_paths"]:

            print("  -", file_path)

        print("\nLearning objectives:")

        for objective in stage["learning_objectives"]:

            print("  -", objective)

        print("\nCompletion criteria:")

        for criterion in stage["completion_criteria"]:

            print("  -", criterion)

    # ======================================
    # Step 12: Print Warnings
    # ======================================

    print("\nWARNINGS")

    if profile["warnings"]:

        for warning in profile["warnings"]:

            print("-", warning)

    else:

        print("No warnings.")

    return profile


# ==========================================
# Test Invalid Inputs
# ==========================================

def test_invalid_inputs(profile: dict):

    # Invalid repository ID.

    try:

        get_repository_learning_order(
            "../invalid_repository"
        )

    except ValueError:

        print("\n[PASS] Invalid repository ID rejection")

    else:

        raise AssertionError(
            "Invalid repository ID was accepted."
        )

    # Invalid stage duration.

    try:

        generate_repository_learning_order(
            repository_id=REPOSITORY_ID,
            max_stage_minutes=0
        )

    except ValueError:

        print("[PASS] Invalid stage duration rejection")

    else:

        raise AssertionError(
            "Invalid stage duration was accepted."
        )

    # Invalid stage number.

    try:

        get_repository_learning_stage(
            repository_id=REPOSITORY_ID,
            stage_number=0
        )

    except ValueError:

        print("[PASS] Invalid stage number rejection")

    else:

        raise AssertionError(
            "Invalid stage number was accepted."
        )

    # Nonexistent stage.

    nonexistent_stage = (
        profile["summary"]["total_learning_stages"] + 1
    )

    try:

        get_repository_learning_stage(
            repository_id=REPOSITORY_ID,
            stage_number=nonexistent_stage
        )

    except FileNotFoundError:

        print("[PASS] Nonexistent stage handling")

    else:

        raise AssertionError(
            "Nonexistent stage was incorrectly returned."
        )


# ==========================================
# Execute All Tests
# ==========================================

if __name__ == "__main__":

    print("=" * 60)

    print("DEPENDENCY LEARNING SERVICE TEST")

    print("=" * 60)

    profile = test_dependency_learning_service()

    test_invalid_inputs(profile)

    print("\n" + "=" * 60)

    print(
        "ALL DEPENDENCY LEARNING SERVICE TESTS PASSED"
    )

    print("=" * 60)
