
import json

from copy import deepcopy

from backend.test_experience_personalizer import (
    create_activity_profile
)

from backend.analysis.experience_personalizer import (
    personalize_learning_activities_by_experience
)

from backend.analysis.learning_preference_personalizer import (
    allocate_learning_minutes,
    personalize_activity_by_preference,
    personalize_learning_activities_by_preference
)


# ==========================================
# Test Learning Time Allocation
# ==========================================

def test_time_allocation():

    percentages = {
        "conceptual_learning": 20,
        "practical_exploration": 65,
        "reflection": 15
    }

    for total_minutes in [1, 7, 15, 30, 60, 90, 121]:

        allocation = allocate_learning_minutes(
            total_minutes,
            percentages
        )

        assert sum(allocation.values()) == total_minutes

        assert all(
            type(minutes) is int and minutes >= 0

            for minutes in allocation.values()
        )

    assert allocate_learning_minutes(
        60,
        percentages
    ) == {
        "conceptual_learning": 12,
        "practical_exploration": 39,
        "reflection": 9
    }

    print("[PASS] Learning time allocation")


# ==========================================
# Test All Learning Preferences
# ==========================================

def test_learning_preferences():

    original_profile = create_activity_profile()

    experience_profile = (
        personalize_learning_activities_by_experience(
            original_profile
        )
    )

    original_snapshot = deepcopy(
        experience_profile
    )

    results = {}

    for preference in [
        "hands_on",
        "documentation",
        "balanced"
    ]:

        profile = deepcopy(experience_profile)

        profile["developer_profile"][
            "learning_preference"
        ] = preference

        profile_snapshot = deepcopy(profile)

        result = (
            personalize_learning_activities_by_preference(
                profile
            )
        )

        assert result["validation"]["is_valid"]

        assert result["status"] == (
            "preference_personalized"
        )

        assert profile == profile_snapshot

        assert len(result["activities"]) == len(
            profile["activities"]
        )

        assert result["summary"][
            "total_estimated_minutes"
        ] == profile["summary"][
            "total_estimated_minutes"
        ]

        results[preference] = result

        print(f"[PASS] Personalization: {preference}")

    assert experience_profile == original_snapshot

    print("[PASS] Original activity profile preservation")

    # Compare learning approaches.

    expected_approaches = {
        "hands_on": "practice_first",
        "documentation": "documentation_first",
        "balanced": "theory_and_practice"
    }

    for preference, result in results.items():

        for activity in result["activities"]:

            if activity["activity_type"] not in {
                "skill_assessment",
                "skill_clarification"
            }:

                assert activity["learning_approach"] == (
                    expected_approaches[preference]
                )

            assert sum(
                activity["learning_time_distribution"][
                    "minute_distribution"
                ].values()
            ) == activity["estimated_minutes"]

        json.dumps(
            result,
            allow_nan=False
        )

    print("[PASS] Learning approach validation")

    print("[PASS] Activity duration preservation")

    print("[PASS] JSON serialization")

    # Compare the same technology activity.

    def get_matplotlib_activity(result):

        return next(

            activity

            for activity in result["activities"]

            if activity["activity_type"] == (
                "technology_learning"
            )

            and "Matplotlib" in activity["technologies"]
        )

    hands_on = get_matplotlib_activity(
        results["hands_on"]
    )

    documentation = get_matplotlib_activity(
        results["documentation"]
    )

    balanced = get_matplotlib_activity(
        results["balanced"]
    )

    def get_minutes(activity, category):

        return activity["learning_time_distribution"][
            "minute_distribution"
        ][category]

    assert get_minutes(
        hands_on,
        "practical_exploration"
    ) > get_minutes(
        documentation,
        "practical_exploration"
    )

    assert get_minutes(
        documentation,
        "conceptual_learning"
    ) > get_minutes(
        hands_on,
        "conceptual_learning"
    )

    assert (
        hands_on["estimated_minutes"]
        == documentation["estimated_minutes"]
        == balanced["estimated_minutes"]
    )

    print("[PASS] Learning preference differentiation")

    # Test special-purpose activities.

    for activity_type, expected_approach in [
        ("skill_assessment", "assessment_first"),
        ("skill_clarification", "clarification_first")
    ]:

        activity = {
            "activity_type": activity_type,
            "estimated_minutes": 15
        }

        for preference in expected_approaches:

            personalized = (
                personalize_activity_by_preference(
                    activity,
                    preference
                )
            )

            assert personalized["learning_approach"] == (
                expected_approach
            )

            assert not personalized["preference_applied"]

            assert personalized["estimated_minutes"] == 15

    print("[PASS] Special-purpose activity preservation")

    # Prevent repeated personalization.

    try:

        personalize_learning_activities_by_preference(
            results["hands_on"]
        )

    except ValueError:

        print("[PASS] Repeated personalization prevention")

    else:

        raise AssertionError(
            "Repeated personalization should be rejected."
        )

    # Display preference comparison.

    print("\nMATPLOTLIB LEARNING PREFERENCE COMPARISON")

    for preference, result in results.items():

        activity = get_matplotlib_activity(result)

        print("\nPreference:", preference)

        print(
            "Approach:",
            activity["learning_approach"]
        )

        print(
            "Duration:",
            activity["estimated_minutes"],
            "minutes"
        )

        print(
            "Time distribution:",
            activity["learning_time_distribution"][
                "minute_distribution"
            ]
        )

        print("Learning instructions:")

        for instruction in activity["learning_instructions"]:

            print("-", instruction)

    return results


if __name__ == "__main__":

    print("=" * 60)

    print("LEARNING PREFERENCE PERSONALIZATION TEST")

    print("=" * 60)

    test_time_allocation()

    test_learning_preferences()

    print("\n" + "=" * 60)

    print(
        "ALL LEARNING PREFERENCE PERSONALIZATION TESTS PASSED"
    )

    print("=" * 60)
