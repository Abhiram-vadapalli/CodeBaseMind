
import json

from backend.schemas.developer_profile import (
    DeveloperProfile
)

from backend.services.skill_gap_service import (
    analyze_repository_skill_gaps
)

from backend.services.dependency_learning_service import (
    generate_repository_learning_order
)

from backend.analysis.learning_activity_generator import (
    generate_learning_activities
)


REPOSITORY_ID = "repo_49e00ae59f8e4aa4bdad330ea64068d4"


def test_learning_activity_generator():

    # Create developer profile.

    developer = DeveloperProfile(
        developer_name="Test Developer",

        experience_level="beginner",

        target_role="data_analyst",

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

        available_days=7,

        hours_per_day=2,

        learning_preference="hands_on",

        learning_objectives=[
            "Understand the repository architecture",
            "Learn data visualization"
        ],

        assigned_task=(
            "Understand the existing analysis notebooks."
        )
    )

    # Generate unified skill gap analysis.

    skill_gap_profile = (
        analyze_repository_skill_gaps(
            repository_id=REPOSITORY_ID,

            developer_profile=developer,

            refresh_profiles=False
        )
    )

    # Generate learning order using current profiles.

    learning_order_profile = (
        generate_repository_learning_order(
            repository_id=REPOSITORY_ID,

            max_stage_minutes=120,

            refresh_profiles=False
        )
    )

    # Generate learning activities.

    result = generate_learning_activities(
        skill_gap_profile,
        learning_order_profile
    )

    assert result["validation"]["is_valid"]

    print("[PASS] Learning activity generation")

    activities = result["activities"]

    # Test orientation and knowledge review.

    assert activities[0]["activity_type"] == (
        "repository_orientation"
    )

    assert activities[-1]["activity_type"] == (
        "knowledge_review"
    )

    print("[PASS] Orientation and knowledge review")

    # Test explicit skill gaps.

    learning_activities = [
        activity
        for activity in activities
        if activity["activity_type"] == (
            "technology_learning"
        )
    ]

    learning_technologies = {
        technology
        for activity in learning_activities
        for technology in activity["technologies"]
    }

    assert learning_technologies == {
        "Matplotlib",
        "Seaborn"
    }

    print("[PASS] Confirmed skill gap activities")

    # Test known technologies.

    review_technologies = {
        technology
        for activity in activities
        if activity["activity_type"] == (
            "technology_review"
        )
        for technology in activity["technologies"]
    }

    assert {
        "Python",
        "Pandas",
        "NumPy"
    }.issubset(review_technologies)

    print("[PASS] Known technology review activities")

    # Test file and technology coverage.

    assert result["validation"][
        "file_coverage_valid"
    ]

    assert result["validation"][
        "technology_coverage_valid"
    ]

    assert result["validation"][
        "learning_group_coverage_valid"
    ]

    print("[PASS] Repository learning coverage")

    # Test activity duration.

    total_minutes = sum(
        activity["estimated_minutes"]
        for activity in activities
    )

    assert total_minutes == result["summary"][
        "total_estimated_minutes"
    ]

    assert result["summary"][
        "available_learning_hours"
    ] == 14

    print("[PASS] Learning duration accounting")

    # Test JSON compatibility.

    json.dumps(
        result,
        ensure_ascii=False,
        allow_nan=False
    )

    print("[PASS] JSON serialization")

    # Display results.

    print("\nLEARNING ACTIVITY SUMMARY")

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    print("\nGENERATED LEARNING ACTIVITIES")

    for activity in activities:

        print(
            activity["activity_id"],
            "|",
            activity["title"],
            "|",
            activity["activity_type"],
            "|",
            activity["priority"],
            "|",
            activity["estimated_minutes"],
            "minutes"
        )

    return result


if __name__ == "__main__":

    print("=" * 60)

    print("LEARNING ACTIVITY GENERATOR TEST")

    print("=" * 60)

    test_learning_activity_generator()

    print("\n" + "=" * 60)

    print(
        "ALL LEARNING ACTIVITY GENERATOR TESTS PASSED"
    )

    print("=" * 60)
