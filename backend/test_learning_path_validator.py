
import json

from copy import deepcopy

from backend.test_daily_schedule_generator import (
    create_budget_allocated_profile
)

from backend.analysis.daily_schedule_generator import (
    generate_daily_learning_schedule
)

from backend.analysis.learning_path_validator import (
    validate_personalized_learning_path,
    finalize_validated_learning_path
)


# ==========================================
# Create Scheduled Learning Path
# ==========================================

def create_scheduled_learning_path(
    available_days=7,
    hours_per_day=2
):

    profile = create_budget_allocated_profile(

        available_days=available_days,

        hours_per_day=hours_per_day
    )

    return generate_daily_learning_schedule(
        profile
    )


# ==========================================
# Test Valid Learning Path
# ==========================================

def test_valid_learning_path():

    profile = create_scheduled_learning_path()

    original_snapshot = deepcopy(profile)

    validation = validate_personalized_learning_path(
        profile
    )

    assert validation["is_valid"], validation["errors"]

    assert validation["failed_checks"] == 0

    assert validation[
        "validation_pass_percentage"
    ] == 100

    assert profile == original_snapshot

    print("[PASS] Centralized learning path validation")

    print("[PASS] Original profile preservation")

    return profile


# ==========================================
# Test Invalid Activity Duration
# ==========================================

def test_invalid_activity_duration(profile):

    corrupted = deepcopy(profile)

    corrupted["activities"][0][
        "estimated_minutes"
    ] = -10

    result = validate_personalized_learning_path(
        corrupted
    )

    assert not result["is_valid"]

    assert "activity_integrity" in (
        result["failed_categories"]
    )

    print("[PASS] Invalid activity duration detection")


# ==========================================
# Test Invalid Dependency
# ==========================================

def test_invalid_dependency(profile):

    corrupted = deepcopy(profile)

    corrupted["activities"][0][
        "prerequisite_activity_ids"
    ].append("unknown_activity")

    result = validate_personalized_learning_path(
        corrupted
    )

    assert not result["is_valid"]

    assert "dependency_integrity" in (
        result["failed_categories"]
    )

    print("[PASS] Invalid dependency detection")


# ==========================================
# Test Invalid Budget
# ==========================================

def test_invalid_budget(profile):

    corrupted = deepcopy(profile)

    corrupted["budget_allocation"]["summary"][
        "remaining_budget_minutes"
    ] += 100

    result = validate_personalized_learning_path(
        corrupted
    )

    assert not result["is_valid"]

    assert "budget_allocation" in (
        result["failed_categories"]
    )

    print("[PASS] Budget inconsistency detection")


# ==========================================
# Test Invalid Daily Schedule
# ==========================================

def test_invalid_daily_schedule(profile):

    corrupted = deepcopy(profile)

    corrupted["daily_schedule"]["days"][0][
        "scheduled_minutes"
    ] = 9999

    result = validate_personalized_learning_path(
        corrupted
    )

    assert not result["is_valid"]

    assert "daily_schedule" in (
        result["failed_categories"]
    )

    print("[PASS] Daily capacity violation detection")


# ==========================================
# Test Invalid Relevance Score
# ==========================================

def test_invalid_relevance_score(profile):

    corrupted = deepcopy(profile)

    corrupted["activities"][0][
        "combined_relevance_score"
    ] = 150

    result = validate_personalized_learning_path(
        corrupted
    )

    assert not result["is_valid"]

    assert "relevance" in (
        result["failed_categories"]
    )

    print("[PASS] Invalid relevance score detection")


# ==========================================
# Test Complete Learning Path
# ==========================================

def test_complete_learning_path():

    profile = create_scheduled_learning_path(

        available_days=90,

        hours_per_day=12
    )

    result = validate_personalized_learning_path(
        profile
    )

    assert result["is_valid"], result["errors"]

    assert result["readiness"] == (
        "valid_complete_learning_path"
    )

    print("[PASS] Complete learning path validation")


# ==========================================
# Test Limited Learning Budget
# ==========================================

def test_limited_learning_budget():

    profile = create_scheduled_learning_path(

        available_days=1,

        hours_per_day=0.5
    )

    result = validate_personalized_learning_path(
        profile
    )

    assert result["is_valid"], result["errors"]

    assert result["readiness"] in {

        "valid_partial_learning_path",

        "valid_empty_learning_path"
    }

    print("[PASS] Limited-budget learning path validation")


# ==========================================
# Test Finalized Learning Path
# ==========================================

def test_finalized_learning_path(profile):

    result = finalize_validated_learning_path(
        profile
    )

    assert result["status"] == (
        "learning_path_validated"
    )

    assert result["validation"]["is_valid"]

    assert result["summary"]["learning_path_valid"]

    assert result["learning_path_validation"][
        "failed_checks"
    ] == 0

    json.dumps(result, allow_nan=False)

    print("[PASS] Final learning path generation")

    print("[PASS] JSON serialization")

    validation = result["learning_path_validation"]

    print("\nFINAL VALIDATION SUMMARY")

    for key in [

        "is_valid",

        "readiness",

        "total_validation_categories",

        "passed_validation_categories",

        "total_checks",

        "passed_checks",

        "failed_checks",

        "validation_pass_percentage"
    ]:

        print(f"{key}: {validation[key]}")

    print("\nVALIDATION CATEGORY RESULTS")

    for category in validation["category_results"]:

        print(

            category["category"],

            "|",

            category["passed_checks"],

            "/",

            category["total_checks"],

            "|",

            "PASS" if category["is_valid"] else "FAIL"
        )

    return result


if __name__ == "__main__":

    print("=" * 60)

    print("PERSONALIZED LEARNING PATH VALIDATION TEST")

    print("=" * 60)

    profile = test_valid_learning_path()

    test_invalid_activity_duration(profile)

    test_invalid_dependency(profile)

    test_invalid_budget(profile)

    test_invalid_daily_schedule(profile)

    test_invalid_relevance_score(profile)

    test_complete_learning_path()

    test_limited_learning_budget()

    test_finalized_learning_path(profile)

    print("\n" + "=" * 60)

    print(
        "ALL PERSONALIZED LEARNING PATH VALIDATION TESTS PASSED"
    )

    print("=" * 60)
