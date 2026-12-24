
import json

from pydantic import ValidationError

from backend.schemas.developer_profile import (
    DeveloperProfile
)


def test_developer_profile():

    print("=" * 60)
    print("DEVELOPER PROFILE SCHEMA TEST")
    print("=" * 60)

    profile = DeveloperProfile(

        developer_name="Abhi",

        experience_level="beginner",

        target_role="ai_ml_engineer",

        years_of_experience=0,

        known_technologies=[
            "Python",
            "SQL",
            "Git",
            "python",
            " SQL "
        ],

        unfamiliar_technologies=[
            "FastAPI",
            "ChromaDB",
            "NetworkX"
        ],

        learning_objectives=[
            "Understand the repository architecture",
            "Learn the retrieval pipeline",
            "Understand LLM integration"
        ],

        available_days=7,

        hours_per_day=2,

        learning_preference="hands_on",

        assigned_task=(
            "Understand the repository retrieval pipeline"
        )
    )

    result = profile.model_dump(mode="json")

    result["total_learning_hours"] = (
        profile.total_learning_hours
    )

    print(json.dumps(result, indent=4))

    assert profile.known_technologies == [
        "Python",
        "SQL",
        "Git"
    ]

    assert profile.total_learning_hours == 14

    print("\n[PASS] Developer profile creation")
    print("[PASS] Technology normalization")
    print("[PASS] Learning time calculation")


    # Test invalid technology overlap

    try:

        DeveloperProfile(
            known_technologies=["Python"],
            unfamiliar_technologies=["python"]
        )

    except ValidationError:

        print("[PASS] Technology overlap validation")

    else:

        raise AssertionError(
            "Technology overlap should be rejected."
        )


    # Test invalid learning duration

    try:

        DeveloperProfile(
            available_days=0
        )

    except ValidationError:

        print("[PASS] Learning duration validation")

    else:

        raise AssertionError(
            "Invalid learning duration should be rejected."
        )


    print("\n" + "=" * 60)
    print("ALL DEVELOPER PROFILE TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":

    test_developer_profile()
