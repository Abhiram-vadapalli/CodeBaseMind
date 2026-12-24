
import json

from copy import deepcopy

from backend.test_learning_relevance_analyzer import (
    create_preference_profile
)

from backend.analysis.learning_relevance_analyzer import (
    analyze_learning_activity_relevances
)

from backend.analysis.learning_time_estimator import (
    calculate_learning_budget,
    analyze_learning_budget,
    identify_oversized_activities,
    estimate_learning_time
)


# ==========================================
# Test Learning Budget Calculation
# ==========================================

def test_learning_budget():

    developer = {
        "available_days": 7,
        "hours_per_day": 2
    }

    budget = calculate_learning_budget(
        developer
    )

    assert budget["daily_available_minutes"] == 120

    assert budget["total_available_minutes"] == 840

    assert budget["total_available_hours"] == 14

    print("[PASS] Learning budget calculation")


# ==========================================
# Test Budget Scenarios
# ==========================================

def test_budget_scenarios():

    budget = calculate_learning_budget({
        "available_days": 7,
        "hours_per_day": 2
    })

    scenarios = [
        (540, "sufficient", 300, 0),
        (840, "fully_utilized", 0, 0),
        (1000, "insufficient", 0, 160)
    ]

    for minutes, status, remaining, deficit in scenarios:

        workload = {
            "total_estimated_minutes": minutes
        }

        result = analyze_learning_budget(
            workload,
            budget
        )

        assert result["budget_status"] == status

        assert result["remaining_minutes"] == remaining

        assert result["deficit_minutes"] == deficit

        assert result["workload_fits_budget"] == (
            minutes <= 840
        )

        print(f"[PASS] Budget scenario: {status}")


# ==========================================
# Test Oversized Activity Detection
# ==========================================

def test_oversized_activity_detection():

    activities = [
        {
            "activity_id": "activity_0001",
            "title": "Repository orientation",
            "activity_type": "repository_orientation",
            "estimated_minutes": 30
        },
        {
            "activity_id": "activity_0002",
            "title": "Review important files",
            "activity_type": "learning_group_review",
            "estimated_minutes": 180
        }
    ]

    result = identify_oversized_activities(
        activities,
        daily_available_minutes=120
    )

    assert len(result) == 1

    assert result[0]["activity_id"] == "activity_0002"

    assert result[0]["excess_minutes"] == 60

    assert result[0]["minimum_sessions_required"] == 2

    print("[PASS] Oversized activity detection")


# ==========================================
# Create Relevance-Analyzed Profile
# ==========================================

def create_relevance_profile():

    profile = create_preference_profile()

    return analyze_learning_activity_relevances(
        profile
    )


# ==========================================
# Test Complete Time Estimation
# ==========================================

def test_learning_time_estimation():

    profile = create_relevance_profile()

    original_snapshot = deepcopy(profile)

    result = estimate_learning_time(
        profile
    )

    assert result["validation"]["is_valid"]

    assert result["status"] == "time_estimated"

    print("[PASS] Unified learning time estimation")

    # Verify original profile preservation.

    assert profile == original_snapshot

    assert result["activities"] == profile["activities"]

    print("[PASS] Original activity preservation")

    estimation = result["time_estimation"]

    workload = estimation["learning_workload"]

    budget = estimation["learning_budget"]

    analysis = estimation["budget_analysis"]

    # Verify workload accounting.

    total_minutes = sum(
        activity["estimated_minutes"]
        for activity in result["activities"]
    )

    assert workload["total_estimated_minutes"] == (
        total_minutes
    )

    assert result["summary"][
        "total_estimated_minutes"
    ] == total_minutes

    print("[PASS] Workload accounting")

    # Verify all time distributions.

    for field in [
        "activity_type_minutes",
        "priority_minutes",
        "relevance_minutes",
        "learning_method_minutes"
    ]:

        assert sum(
            workload[field].values()
        ) == total_minutes

    print("[PASS] Time distribution validation")

    # Verify learning budget.

    assert budget["total_available_minutes"] == 840

    assert budget["daily_available_minutes"] == 120

    print("[PASS] Developer learning budget preservation")

    # Verify budget accounting.

    assert (

        budget["total_available_minutes"]
        + analysis["deficit_minutes"]

        == total_minutes
        + analysis["remaining_minutes"]
    )

    print("[PASS] Learning budget balance")

    # Verify JSON compatibility.

    json.dumps(
        result,
        allow_nan=False
    )

    print("[PASS] JSON serialization")

    # Prevent repeated time estimation.

    try:

        estimate_learning_time(result)

    except ValueError:

        print("[PASS] Repeated estimation prevention")

    else:

        raise AssertionError(
            "Repeated estimation should be rejected."
        )

    # Display results.

    print("\nLEARNING BUDGET")

    for key, value in budget.items():

        print(f"{key}: {value}")

    print("\nLEARNING WORKLOAD")

    for key, value in workload.items():

        print(f"{key}: {value}")

    print("\nBUDGET ANALYSIS")

    for key, value in analysis.items():

        print(f"{key}: {value}")

    print("\nOVERSIZED ACTIVITIES")

    for activity in estimation["oversized_activities"]:

        print(
            activity["title"],
            "|",
            activity["estimated_minutes"],
            "minutes",
            "| Minimum sessions:",
            activity["minimum_sessions_required"]
        )

    if not estimation["oversized_activities"]:

        print("No oversized activities detected.")

    print("\nRECOMMENDATIONS")

    for recommendation in estimation["recommendations"]:

        print("-", recommendation)

    return result


if __name__ == "__main__":

    print("=" * 60)

    print("LEARNING TIME ESTIMATION TEST")

    print("=" * 60)

    test_learning_budget()

    test_budget_scenarios()

    test_oversized_activity_detection()

    test_learning_time_estimation()

    print("\n" + "=" * 60)

    print("ALL LEARNING TIME ESTIMATION TESTS PASSED")

    print("=" * 60)
