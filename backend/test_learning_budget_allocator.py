
import json

from copy import deepcopy

from backend.test_activity_dependency_manager import (
    create_time_estimated_profile
)

from backend.analysis.activity_dependency_manager import (
    manage_activity_dependencies
)

from backend.analysis.learning_time_estimator import (
    calculate_learning_budget
)

from backend.analysis.learning_budget_allocator import (
    allocate_learning_budget
)


# ==========================================
# Create Dependency-Managed Profile
# ==========================================

def create_dependency_managed_profile(
    available_days=7,
    hours_per_day=2
):

    profile = create_time_estimated_profile()

    # Set the developer's requested learning budget.

    profile["developer_profile"][
        "available_days"
    ] = available_days

    profile["developer_profile"][
        "hours_per_day"
    ] = hours_per_day

    profile["developer_profile"][
        "total_learning_hours"
    ] = available_days * hours_per_day

    # Regenerate time estimation for the new budget.

    profile["status"] = "relevance_analyzed"

    from backend.analysis.learning_time_estimator import (
        estimate_learning_time
    )

    profile = estimate_learning_time(profile)

    return manage_activity_dependencies(profile)


# ==========================================
# Validate Allocation Result
# ==========================================

def verify_allocation(result):

    assert result["validation"]["is_valid"]

    allocation = result["budget_allocation"]

    summary = allocation["summary"]

    allocated = allocation["allocated_activities"]

    deferred = allocation["deferred_activities"]

    allocated_ids = {
        activity["activity_id"]
        for activity in allocated
    }

    deferred_ids = {
        activity["activity_id"]
        for activity in deferred
    }

    original_ids = {
        activity["activity_id"]
        for activity in result["activities"]
    }

    assert not allocated_ids.intersection(
        deferred_ids
    )

    assert allocated_ids | deferred_ids == original_ids

    assert summary["total_allocated_minutes"] <= (
        summary["total_available_minutes"]
    )

    assert (

        summary["total_allocated_minutes"]

        + summary["remaining_budget_minutes"]

        == summary["total_available_minutes"]
    )

    assert (

        summary["total_allocated_minutes"]

        + summary["total_deferred_minutes"]

        == summary["total_workload_minutes"]
    )

    positions = {
        activity["activity_id"]: position
        for position, activity in enumerate(allocated)
    }

    for activity in allocated:

        for prerequisite in activity[
            "prerequisite_activity_ids"
        ]:

            assert prerequisite in allocated_ids

            assert positions[prerequisite] < positions[
                activity["activity_id"]
            ]

    json.dumps(result, allow_nan=False)


# ==========================================
# Test Sufficient Budget
# ==========================================

def test_sufficient_budget():

    profile = create_dependency_managed_profile(
        available_days=90,
        hours_per_day=12
    )

    result = allocate_learning_budget(profile)

    verify_allocation(result)

    summary = result["budget_allocation"]["summary"]

    assert summary["allocation_status"] == (
        "fully_allocated"
    )

    assert summary["total_deferred_activities"] == 0

    assert summary["workload_coverage_percentage"] == 100

    print("[PASS] Sufficient budget allocation")


# ==========================================
# Test Insufficient Budget
# ==========================================

def test_insufficient_budget():

    profile = create_dependency_managed_profile(
        available_days=1,
        hours_per_day=0.5
    )

    result = allocate_learning_budget(profile)

    verify_allocation(result)

    summary = result["budget_allocation"]["summary"]

    assert summary["total_deferred_activities"] > 0

    assert summary["total_allocated_minutes"] <= 30

    print("[PASS] Insufficient budget allocation")

    print("[PASS] Prerequisite preservation")


# ==========================================
# Test Normal Developer Budget
# ==========================================

def test_normal_budget():

    profile = create_dependency_managed_profile()

    original_snapshot = deepcopy(profile)

    result = allocate_learning_budget(profile)

    verify_allocation(result)

    assert profile == original_snapshot

    assert result["activities"] == profile["activities"]

    assert result["status"] == "budget_allocated"

    print("[PASS] Normal learning budget allocation")

    print("[PASS] Original profile preservation")

    print("[PASS] Workload accounting")

    print("[PASS] Dependency order validation")

    print("[PASS] JSON serialization")

    allocation = result["budget_allocation"]

    print("\nBUDGET ALLOCATION SUMMARY")

    for key, value in allocation["summary"].items():

        print(f"{key}: {value}")

    print("\nALLOCATED ACTIVITIES")

    for activity in allocation["allocated_activities"]:

        print(
            activity["allocation_position"],
            "|",
            activity["title"],
            "|",
            activity["estimated_minutes"],
            "minutes"
        )

    print("\nDEFERRED ACTIVITIES")

    for activity in allocation["deferred_activities"]:

        print(
            activity["title"],
            "|",
            activity["estimated_minutes"],
            "minutes"
        )

    if not allocation["deferred_activities"]:

        print("No deferred activities.")

    return result


if __name__ == "__main__":

    print("=" * 60)

    print("LEARNING BUDGET ALLOCATION TEST")

    print("=" * 60)

    test_sufficient_budget()

    test_insufficient_budget()

    test_normal_budget()

    print("\n" + "=" * 60)

    print("ALL LEARNING BUDGET ALLOCATION TESTS PASSED")

    print("=" * 60)
