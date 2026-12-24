
import json

from copy import deepcopy

from backend.test_learning_budget_allocator import (
    create_dependency_managed_profile
)

from backend.analysis.learning_budget_allocator import (
    allocate_learning_budget
)

from backend.analysis.daily_schedule_generator import (
    distribute_session_learning_minutes,
    schedule_allocated_activities,
    generate_daily_learning_schedule
)


# ==========================================
# Test Learning Method Distribution
# ==========================================

def test_learning_method_distribution():

    distribution = {
        "hands_on": 105,
        "documentation": 45
    }

    result = distribute_session_learning_minutes(
        distribution,
        session_minutes=120
    )

    assert result["hands_on"] == 84

    assert result["documentation"] == 36

    assert sum(result.values()) == 120

    print("[PASS] Learning method distribution")


# ==========================================
# Test Activity Splitting
# ==========================================

def test_activity_splitting():

    activity = {

        "activity_id": "activity_0001",

        "activity_type": "technology_learning",

        "title": "Learn Matplotlib",

        "description": "Understand data visualization.",

        "priority": "high",

        "relevance_level": "high",

        "estimated_minutes": 150,

        "learning_objectives": [
            "Understand Matplotlib visualization"
        ],

        "source_files": ["eda2.ipynb"],

        "technologies": ["Matplotlib"],

        "prerequisite_activity_ids": [],

        "learning_time_distribution": {

            "minute_distribution": {

                "hands_on": 105,

                "documentation": 45
            }
        }
    }

    schedule = schedule_allocated_activities(

        activities=[activity],

        available_days=2,

        daily_minutes=120
    )

    assert schedule[0]["scheduled_minutes"] == 120

    assert schedule[1]["scheduled_minutes"] == 30

    first_session = schedule[0]["sessions"][0]

    final_session = schedule[1]["sessions"][0]

    assert first_session["is_first_session"]

    assert not first_session["is_final_session"]

    assert final_session["is_final_session"]

    assert final_session["activity_remaining_minutes"] == 0

    assert final_session["total_activity_sessions"] == 2

    assert (

        first_session["learning_method_minutes"]["hands_on"]

        + final_session["learning_method_minutes"]["hands_on"]

        == 105
    )

    print("[PASS] Multi-day activity splitting")


# ==========================================
# Create Budget-Allocated Profile
# ==========================================

def create_budget_allocated_profile(
    available_days=7,
    hours_per_day=2
):

    profile = create_dependency_managed_profile(

        available_days=available_days,

        hours_per_day=hours_per_day
    )

    return allocate_learning_budget(profile)


# ==========================================
# Test Complete Schedule Generation
# ==========================================

def test_daily_schedule_generation():

    profile = create_budget_allocated_profile()

    original_snapshot = deepcopy(profile)

    result = generate_daily_learning_schedule(
        profile
    )

    assert result["validation"]["is_valid"]

    assert result["status"] == "schedule_generated"

    print("[PASS] Unified daily schedule generation")

    assert profile == original_snapshot

    assert result["activities"] == profile["activities"]

    print("[PASS] Original profile preservation")

    daily_schedule = result["daily_schedule"]

    days = daily_schedule["days"]

    summary = daily_schedule["summary"]

    assert len(days) == 7

    assert all(

        day["scheduled_minutes"] <= 120

        for day in days
    )

    print("[PASS] Daily capacity validation")

    allocated = profile["budget_allocation"][
        "allocated_activities"
    ]

    expected_minutes = sum(

        activity["estimated_minutes"]

        for activity in allocated
    )

    assert summary["total_scheduled_minutes"] == (
        expected_minutes
    )

    assert sum(

        day["scheduled_minutes"]

        for day in days

    ) == expected_minutes

    print("[PASS] Workload preservation")

    assert (

        summary["total_scheduled_minutes"]

        + summary["total_unscheduled_budget_minutes"]

        == 840
    )

    print("[PASS] Learning budget balance")

    # Verify prerequisites are completed before
    # their dependent activities begin.

    completed_ids = set()

    scheduled_ids = set()

    for day in days:

        for session in day["sessions"]:

            assert set(

                session["prerequisite_activity_ids"]

            ).issubset(completed_ids)

            scheduled_ids.add(
                session["activity_id"]
            )

            if session["is_final_session"]:

                completed_ids.add(
                    session["activity_id"]
                )

    assert completed_ids == {

        activity["activity_id"]

        for activity in allocated
    }

    print("[PASS] Dependency-aware session scheduling")

    deferred_ids = set(

        profile["budget_allocation"][
            "deferred_activity_ids"
        ]
    )

    assert not scheduled_ids.intersection(
        deferred_ids
    )

    print("[PASS] Deferred activity exclusion")

    assert result["validation"][
        "learning_method_preservation_valid"
    ]

    print("[PASS] Learning preference preservation")

    json.dumps(result, allow_nan=False)

    print("[PASS] JSON serialization")

    # Display final results.

    print("\nDAILY SCHEDULE SUMMARY")

    for key, value in summary.items():

        print(f"{key}: {value}")

    print("\nPERSONALIZED LEARNING SCHEDULE")

    for day in days:

        print("\n" + "-" * 60)

        print(f"DAY {day['day_number']}")

        print(
            "Scheduled:",
            day["scheduled_minutes"],
            "/",
            day["available_minutes"],
            "minutes"
        )

        for session in day["sessions"]:

            print(
                "  -",
                session["title"],
                "| Session",
                session["session_number"],
                "/",
                session["total_activity_sessions"],
                "|",
                session["scheduled_minutes"],
                "minutes"
            )

        if not day["sessions"]:

            print("  No scheduled activities.")

        print(
            "Remaining:",
            day["remaining_minutes"],
            "minutes"
        )

    return result


# ==========================================
# Test Empty Allocation
# ==========================================

def test_empty_allocation():

    profile = create_budget_allocated_profile(
        available_days=1,
        hours_per_day=0.5
    )

    # Create an empty allocation fixture.

    allocation = profile["budget_allocation"]

    allocation["deferred_activities"] = deepcopy(
        profile["activities"]
    )

    allocation["deferred_activity_ids"] = [

        activity["activity_id"]

        for activity in profile["activities"]
    ]

    allocation["allocated_activities"] = []

    allocation["allocated_activity_ids"] = []

    result = generate_daily_learning_schedule(
        profile
    )

    summary = result["daily_schedule"]["summary"]

    assert summary["total_learning_sessions"] == 0

    assert summary["total_scheduled_minutes"] == 0

    assert summary["total_unscheduled_budget_minutes"] == 30

    assert summary["planned_completion_day"] is None

    print("[PASS] Empty allocation scheduling")


if __name__ == "__main__":

    print("=" * 60)

    print("DAILY LEARNING SCHEDULE GENERATION TEST")

    print("=" * 60)

    test_learning_method_distribution()

    test_activity_splitting()

    test_daily_schedule_generation()

    test_empty_allocation()

    print("\n" + "=" * 60)

    print("ALL DAILY LEARNING SCHEDULE TESTS PASSED")

    print("=" * 60)
