
import json

from copy import deepcopy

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

from backend.analysis.experience_personalizer import (
    calculate_experience_duration,
    personalize_learning_activities_by_experience
)


REPOSITORY_ID = "repo_49e00ae59f8e4aa4bdad330ea64068d4"


# ==========================================
# Generate Original Activity Profile
# ==========================================

def create_activity_profile():

    developer = DeveloperProfile(

        developer_name="Test Developer",

        experience_level="beginner",

        target_role="data_analyst",

        known_technologies=[
            "Python",
            "Pandas",
            "NumPy"
        ],

        unfamiliar_technologies=[
            "Matplotlib",
            "Seaborn"
        ],

        available_days=7,

        hours_per_day=2,

        learning_preference="hands_on"
    )

    skill_gap_profile = analyze_repository_skill_gaps(

        repository_id=REPOSITORY_ID,

        developer_profile=developer,

        refresh_profiles=False
    )

    learning_order_profile = (
        generate_repository_learning_order(

            repository_id=REPOSITORY_ID,

            refresh_profiles=False
        )
    )

    return generate_learning_activities(
        skill_gap_profile,
        learning_order_profile
    )


# ==========================================
# Test Duration Calculation
# ==========================================

def test_duration_calculation():

    expected = {
        "beginner": 90,
        "intermediate": 60,
        "advanced": 45
    }

    for experience, expected_minutes in expected.items():

        result = calculate_experience_duration(

            base_minutes=60,

            activity_type="technology_learning",

            experience_level=experience
        )

        assert result[
            "experience_adjusted_minutes"
        ] == expected_minutes

    print("[PASS] Experience duration calculation")


# ==========================================
# Test Experience Personalization
# ==========================================

def test_experience_personalization():

    original_profile = create_activity_profile()

    original_snapshot = deepcopy(
        original_profile
    )

    results = {}

    for experience in [
        "beginner",
        "intermediate",
        "advanced"
    ]:

        # Reuse the same activities to isolate
        # the effect of experience personalization.

        profile = deepcopy(original_profile)

        profile["developer_profile"][
            "experience_level"
        ] = experience

        profile_snapshot = deepcopy(profile)

        result = (
            personalize_learning_activities_by_experience(
                profile
            )
        )

        assert result["validation"]["is_valid"]

        assert profile == profile_snapshot

        assert len(result["activities"]) == len(
            original_profile["activities"]
        )

        assert result["status"] == (
            "experience_personalized"
        )

        results[experience] = result

        print(
            f"[PASS] Personalization: {experience}"
        )

    # Original activity profile remains unchanged.

    assert original_profile == original_snapshot

    print("[PASS] Original activity preservation")

    # Compare total estimated durations.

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

    assert intermediate_minutes == original_profile[
        "summary"
    ]["total_estimated_minutes"]

    print("[PASS] Experience-based duration ordering")

    # Explicitly unfamiliar technologies
    # must remain learning activities.

    for experience, result in results.items():

        learning_technologies = {

            technology

            for activity in result["activities"]

            if activity["activity_type"]
            == "technology_learning"

            for technology in activity["technologies"]
        }

        assert learning_technologies == {
            "Matplotlib",
            "Seaborn"
        }

        for activity in result["activities"]:

            if activity["activity_type"] in {
                "skill_assessment",
                "skill_clarification"
            }:

                assert activity[
                    "estimated_minutes"
                ] == activity[
                    "base_estimated_minutes"
                ]

        json.dumps(
            result,
            allow_nan=False
        )

    print("[PASS] Skill classification preservation")

    print("[PASS] Assessment duration preservation")

    print("[PASS] JSON serialization")

    # Prevent accidental repeated personalization.

    try:

        personalize_learning_activities_by_experience(
            results["beginner"]
        )

    except ValueError:

        print("[PASS] Repeated personalization prevention")

    else:

        raise AssertionError(
            "Repeated personalization should be rejected."
        )

    # Display comparison.

    print("\nEXPERIENCE DURATION COMPARISON")

    for experience, result in results.items():

        print(

            experience.title(),

            "|",

            result["summary"][
                "total_estimated_minutes"
            ],

            "minutes",

            "|",

            result["summary"][
                "total_estimated_hours"
            ],

            "hours"
        )

    # Display beginner learning activities.

    print("\nBEGINNER PERSONALIZED ACTIVITIES")

    for activity in results["beginner"]["activities"]:

        print(

            activity["activity_id"],

            "|",

            activity["title"],

            "| Base:",

            activity["base_estimated_minutes"],

            "| Adjusted:",

            activity["estimated_minutes"],

            "| Depth:",

            activity["learning_depth"]
        )


if __name__ == "__main__":

    print("=" * 60)

    print("EXPERIENCE PERSONALIZATION TEST")

    print("=" * 60)

    test_duration_calculation()

    test_experience_personalization()

    print("\n" + "=" * 60)

    print(
        "ALL EXPERIENCE PERSONALIZATION TESTS PASSED"
    )

    print("=" * 60)
