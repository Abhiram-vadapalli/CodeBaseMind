
import json

from pathlib import Path
from copy import deepcopy

from backend.config import STORAGE_DIR

from backend.schemas.developer_profile import (
    DeveloperProfile
)

from backend.services.personalized_learning_path_service import (
    generate_personalized_learning_path
)

from backend.test_personalized_learning_path_service import (
    create_developer_profile,
    REPOSITORY_ID
)


# ==========================================
# Generate Learning Path for a Scenario
# ==========================================

def generate_scenario(**overrides):

    profile_data = create_developer_profile().model_dump(
        mode="json"
    )

    profile_data.update(overrides)

    developer = DeveloperProfile.model_validate(
        profile_data
    )

    original_profile = deepcopy(
        developer.model_dump(mode="json")
    )

    result = generate_personalized_learning_path(

        repository_id=REPOSITORY_ID,

        developer_profile=developer,

        refresh_profiles=False,

        max_stage_minutes=120
    )

    assert developer.model_dump(
        mode="json"
    ) == original_profile

    verify_learning_path(result)

    return result


# ==========================================
# Common Learning Path Validation
# ==========================================

def verify_learning_path(result):

    assert result["repository_id"] == REPOSITORY_ID

    assert result["status"] == (
        "learning_path_validated"
    )

    assert result["validation"]["is_valid"]

    assert result["learning_path_validation"][
        "failed_checks"
    ] == 0

    assert result["pipeline_execution"][
        "completed_pipeline_stages"
    ] == 11

    assert result["pipeline_execution"][
        "failed_pipeline_stages"
    ] == 0

    assert result["input_profiles"][
        "input_profiles_consistent"
    ]

    allocation = result["budget_allocation"]

    summary = allocation["summary"]

    budget = result["time_estimation"][
        "learning_budget"
    ]

    days = result["daily_schedule"]["days"]

    assert len(days) == budget["available_days"]

    assert all(

        day["scheduled_minutes"]
        <= budget["daily_available_minutes"]

        for day in days
    )

    assert sum(

        day["scheduled_minutes"]

        for day in days

    ) == summary["total_allocated_minutes"]

    assert (

        summary["total_allocated_minutes"]

        + summary["remaining_budget_minutes"]

        == budget["total_available_minutes"]
    )

    allocated_ids = set(
        allocation["allocated_activity_ids"]
    )

    deferred_ids = set(
        allocation["deferred_activity_ids"]
    )

    assert not allocated_ids.intersection(
        deferred_ids
    )

    completed_ids = set()

    for day in days:

        for session in day["sessions"]:

            assert session["activity_id"] in allocated_ids

            assert set(

                session["prerequisite_activity_ids"]

            ).issubset(completed_ids)

            if session["is_final_session"]:

                completed_ids.add(
                    session["activity_id"]
                )

    assert completed_ids == allocated_ids

    json.dumps(result, allow_nan=False)


# ==========================================
# Test Experience Personalization
# ==========================================

def test_experience_personalization():

    results = {}

    for level in [
        "beginner",
        "intermediate",
        "advanced"
    ]:

        results[level] = generate_scenario(

            experience_level=level,

            learning_preference="hands_on"
        )

        assert all(

            activity["experience_level"] == level

            for activity in results[level]["activities"]
        )

    beginner_minutes = results["beginner"][
        "summary"
    ]["total_estimated_minutes"]

    intermediate_minutes = results["intermediate"][
        "summary"
    ]["total_estimated_minutes"]

    advanced_minutes = results["advanced"][
        "summary"
    ]["total_estimated_minutes"]

    assert (

        beginner_minutes

        > intermediate_minutes

        > advanced_minutes
    )

    print("[PASS] Experience-based personalization")

    print("\nEXPERIENCE COMPARISON")

    print(
        "Beginner:",
        beginner_minutes,
        "minutes"
    )

    print(
        "Intermediate:",
        intermediate_minutes,
        "minutes"
    )

    print(
        "Advanced:",
        advanced_minutes,
        "minutes"
    )

    return results


# ==========================================
# Test Learning Preference Personalization
# ==========================================

def test_learning_preferences(beginner_result):

    results = {
        "hands_on": beginner_result
    }

    for preference in [
        "documentation",
        "balanced"
    ]:

        results[preference] = generate_scenario(

            experience_level="beginner",

            learning_preference=preference
        )

    workload_minutes = set()

    practical_minutes = {}

    conceptual_minutes = {}

    for preference, result in results.items():

        assert all(

            activity["learning_preference"]
            == preference

            for activity in result["activities"]
        )

        workload = result["time_estimation"][
            "learning_workload"
        ]

        workload_minutes.add(
            workload["total_estimated_minutes"]
        )

        methods = workload["learning_method_minutes"]

        practical_minutes[preference] = methods.get(
            "practical_exploration", 0
        )

        conceptual_minutes[preference] = methods.get(
            "conceptual_learning", 0
        )

    # Learning preferences must not change
    # the total activity duration.

    assert len(workload_minutes) == 1

    assert (

        practical_minutes["hands_on"]

        > practical_minutes["balanced"]

        > practical_minutes["documentation"]
    )

    assert (

        conceptual_minutes["documentation"]

        > conceptual_minutes["balanced"]

        > conceptual_minutes["hands_on"]
    )

    print("[PASS] Learning preference personalization")

    print("[PASS] Learning duration preservation")

    print("\nLEARNING PREFERENCE COMPARISON")

    for preference in results:

        print(

            preference,

            "| Practical:",

            practical_minutes[preference],

            "| Conceptual:",

            conceptual_minutes[preference]
        )

    return results


# ==========================================
# Test Assigned Task Relevance
# ==========================================

def test_assigned_task_relevance():

    result = generate_scenario(

        learning_objectives=[
            "Learn Matplotlib visualization"
        ],

        assigned_task="Learn Matplotlib visualization"
    )

    matplotlib_activities = [

        activity

        for activity in result["activities"]

        if activity["activity_type"]
        == "technology_learning"

        and "matplotlib" in {

            technology.casefold()

            for technology in activity["technologies"]
        }
    ]

    assert matplotlib_activities, (
        "Expected a Matplotlib learning activity."
    )

    assert all(

        activity["task_relevance_score"] > 0

        and activity["relevance_scoring_mode"]
        == "objectives_and_task"

        for activity in matplotlib_activities
    )

    assert result["relevance_analysis"][
        "assigned_task_available"
    ]

    print("[PASS] Assigned task relevance")

    # Verify objective-only mode.

    objective_only = generate_scenario(

        assigned_task=None
    )

    assert all(

        activity["task_relevance_score"] is None

        and activity["relevance_scoring_mode"]
        == "objectives_only"

        for activity in objective_only["activities"]
    )

    print("[PASS] Objective-only relevance analysis")


# ==========================================
# Test Learning Budget Constraints
# ==========================================

def test_learning_budget_constraints():

    limited = generate_scenario(

        available_days=1,

        hours_per_day=0.5
    )

    limited_summary = limited["summary"]

    assert limited_summary[
        "total_scheduled_minutes"
    ] <= 30

    assert limited_summary[
        "total_deferred_activities"
    ] > 0

    assert limited_summary[
        "learning_path_readiness"
    ] in {

        "valid_empty_learning_path",

        "valid_partial_learning_path"
    }

    print("[PASS] Limited learning budget")

    sufficient = generate_scenario(

        available_days=30,

        hours_per_day=2
    )

    sufficient_summary = sufficient["summary"]

    assert sufficient_summary[
        "total_deferred_activities"
    ] == 0

    assert sufficient_summary[
        "learning_path_readiness"
    ] == "valid_complete_learning_path"

    assert sufficient_summary[
        "total_scheduled_minutes"
    ] == sufficient_summary[
        "total_estimated_minutes"
    ]

    print("[PASS] Sufficient learning budget")

    return limited, sufficient


# ==========================================
# Test Invalid Repository ID
# ==========================================

def test_invalid_repository_id():

    try:

        generate_personalized_learning_path(

            repository_id="invalid_repository",

            developer_profile=create_developer_profile()
        )

    except ValueError:

        print("[PASS] Invalid repository ID rejection")

    else:

        raise AssertionError(
            "Invalid repository ID should be rejected."
        )


# ==========================================
# Save Sample Learning Path
# ==========================================

def save_sample_learning_path(result):

    output_directory = (
        STORAGE_DIR / "learning_path_test_reports"
    )

    output_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    output_file = (
        output_directory
        / f"{REPOSITORY_ID}_sample.json"
    )

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(

            result,

            file,

            indent=2,

            ensure_ascii=False,

            allow_nan=False
        )

    print("[PASS] Sample learning path exported")

    print(f"Saved to: {output_file}")

    return output_file


# ==========================================
# Display Final Integration Summary
# ==========================================

def display_integration_summary(result):

    summary = result["summary"]

    validation = result["learning_path_validation"]

    print("\nFINAL INTEGRATION SUMMARY")

    print(
        "Repository:",
        result["repository_id"]
    )

    print(
        "Total pipeline stages:",
        result["pipeline_execution"][
            "total_pipeline_stages"
        ]
    )

    print(
        "Total activities:",
        summary["total_activities"]
    )

    print(
        "Allocated activities:",
        summary["total_allocated_activities"]
    )

    print(
        "Deferred activities:",
        summary["total_deferred_activities"]
    )

    print(
        "Scheduled days:",
        summary["total_scheduled_days"]
    )

    print(
        "Learning sessions:",
        summary["total_learning_sessions"]
    )

    print(
        "Scheduled minutes:",
        summary["total_scheduled_minutes"]
    )

    print(
        "Validation checks:",
        validation["total_checks"]
    )

    print(
        "Failed checks:",
        validation["failed_checks"]
    )

    print(
        "Validation percentage:",
        validation["validation_pass_percentage"]
    )

    print(
        "Readiness:",
        validation["readiness"]
    )


# ==========================================
# Execute Integration Tests
# ==========================================

if __name__ == "__main__":

    print("=" * 60)

    print("PERSONALIZED LEARNING PATH INTEGRATION TEST")

    print("=" * 60)

    experience_results = (
        test_experience_personalization()
    )

    beginner_result = experience_results["beginner"]

    test_learning_preferences(
        beginner_result
    )

    test_assigned_task_relevance()

    test_learning_budget_constraints()

    test_invalid_repository_id()

    save_sample_learning_path(
        beginner_result
    )

    display_integration_summary(
        beginner_result
    )

    print("\n" + "=" * 60)

    print(
        "ALL PERSONALIZED LEARNING PATH "
        "INTEGRATION TESTS PASSED"
    )

    print("=" * 60)
