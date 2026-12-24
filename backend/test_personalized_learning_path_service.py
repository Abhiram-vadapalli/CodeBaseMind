
import json

from copy import deepcopy

from backend.schemas.developer_profile import (
    DeveloperProfile
)

from backend.services.personalized_learning_path_service import (
    generate_personalized_learning_path
)


REPOSITORY_ID = (
    "repo_49e00ae59f8e4aa4bdad330ea64068d4"
)


# ==========================================
# Create Developer Profile
# ==========================================

def create_developer_profile():

    return DeveloperProfile(

        developer_name="Test Developer",

        experience_level="beginner",

        target_role="data_analyst",

        years_of_experience=0,

        known_technologies=[

            "Python",

            "Pandas",

            "NumPy",

            "SQL"
        ],

        unfamiliar_technologies=[

            "Matplotlib",

            "Seaborn"
        ],

        learning_objectives=[

            "Understand the repository architecture",

            "Learn Matplotlib and Seaborn visualization",

            "Understand data analysis notebooks"
        ],

        available_days=7,

        hours_per_day=2,

        learning_preference="hands_on",

        assigned_task=(
            "Understand the data analysis notebooks "
            "and improve data visualization skills."
        )
    )


# ==========================================
# Test Unified Learning Path Service
# ==========================================

def test_personalized_learning_path_service():

    developer_profile = create_developer_profile()

    original_developer = deepcopy(
        developer_profile.model_dump(mode="json")
    )

    result = generate_personalized_learning_path(

        repository_id=REPOSITORY_ID,

        developer_profile=developer_profile,

        refresh_profiles=False,

        max_stage_minutes=120
    )

    # Verify final service status.

    assert result["status"] == (
        "learning_path_validated"
    )

    assert result["validation"]["is_valid"]

    print("[PASS] Unified learning path generation")

    # Verify repository identity.

    assert result["repository_id"] == REPOSITORY_ID

    print("[PASS] Repository identity preservation")

    # Verify developer profile.

    assert developer_profile.model_dump(
        mode="json"
    ) == original_developer

    assert result["developer_profile"][
        "developer_name"
    ] == "Test Developer"

    assert result["developer_profile"][
        "total_learning_hours"
    ] == 14

    print("[PASS] Developer profile preservation")

    # Verify pipeline execution.

    execution = result["pipeline_execution"]

    assert execution["total_pipeline_stages"] == 11

    assert execution["completed_pipeline_stages"] == 11

    assert execution["failed_pipeline_stages"] == 0

    print("[PASS] All pipeline stages completed")

    # Verify input profile consistency.

    assert result["input_profiles"][
        "input_profiles_consistent"
    ]

    print("[PASS] Input profile consistency")

    # Verify daily schedule.

    schedule = result["daily_schedule"]

    assert len(schedule["days"]) == 7

    assert all(

        day["scheduled_minutes"] <= 120

        for day in schedule["days"]
    )

    print("[PASS] Personalized daily schedule")

    # Verify budget consistency.

    summary = result["summary"]

    assert (

        summary["total_scheduled_minutes"]

        + summary["total_unscheduled_budget_minutes"]

        == 840
    )

    print("[PASS] Learning budget consistency")

    # Verify centralized validation.

    validation = result["learning_path_validation"]

    assert validation["is_valid"]

    assert validation["failed_checks"] == 0

    print("[PASS] Centralized validation")

    # Verify JSON compatibility.

    json.dumps(
        result,
        allow_nan=False
    )

    print("[PASS] JSON serialization")

    # Display execution results.

    print("\nPIPELINE EXECUTION")

    for stage in execution["stages"]:

        print(

            stage["stage"],

            "|",

            stage["status"],

            "|",

            stage["execution_time_ms"],

            "ms"
        )

    print("\nLEARNING PATH SUMMARY")

    for key in [

        "total_activities",

        "total_allocated_activities",

        "total_deferred_activities",

        "total_estimated_minutes",

        "total_allocated_minutes",

        "total_scheduled_days",

        "total_learning_sessions",

        "total_scheduled_minutes",

        "total_unscheduled_budget_minutes",

        "learning_path_readiness",

        "generation_time_seconds"
    ]:

        print(f"{key}: {summary[key]}")

    print("\nPERSONALIZED DAILY SCHEDULE")

    for day in schedule["days"]:

        print(

            f"\nDAY {day['day_number']}",

            "|",

            day["scheduled_minutes"],

            "minutes"
        )

        for session in day["sessions"]:

            print(

                " -",

                session["title"],

                "|",

                session["scheduled_minutes"],

                "minutes"
            )

        if not day["sessions"]:

            print(" - No scheduled activities")

    print("\nFINAL VALIDATION")

    print(

        "Validation percentage:",

        validation["validation_pass_percentage"]
    )

    print(

        "Readiness:",

        validation["readiness"]
    )

    return result


if __name__ == "__main__":

    print("=" * 60)

    print("PERSONALIZED LEARNING PATH SERVICE TEST")

    print("=" * 60)

    test_personalized_learning_path_service()

    print("\n" + "=" * 60)

    print(
        "ALL PERSONALIZED LEARNING PATH SERVICE TESTS PASSED"
    )

    print("=" * 60)