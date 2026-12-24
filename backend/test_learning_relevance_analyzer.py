
import json

from copy import deepcopy

from backend.test_experience_personalizer import (
    create_activity_profile
)

from backend.analysis.experience_personalizer import (
    personalize_learning_activities_by_experience
)

from backend.analysis.learning_preference_personalizer import (
    personalize_learning_activities_by_preference
)

from backend.analysis.learning_relevance_analyzer import (
    extract_relevance_keywords,
    calculate_activity_relevance,
    analyze_learning_activity_relevances
)


# ==========================================
# Test Keyword Normalization
# ==========================================

def test_keyword_normalization():

    keywords = extract_relevance_keywords(
        "Learn Python3 and data visualisation "
        "using Matplotlib notebooks"
    )

    assert {
        "python",
        "data",
        "visualization",
        "matplotlib",
        "notebook"
    }.issubset(set(keywords))

    assert "learn" not in keywords

    assert "and" not in keywords

    print("[PASS] Keyword normalization")


# ==========================================
# Test Relevance Calculation
# ==========================================

def test_relevance_calculation():

    query_keywords = [
        "matplotlib",
        "visualization"
    ]

    evidence = {
        "technology": ["matplotlib"],

        "file_path": ["visualization"],

        "activity_content": [
            "matplotlib",
            "visualization"
        ]
    }

    result = calculate_activity_relevance(
        query_keywords,
        evidence
    )

    assert result["relevance_score"] == 62.5

    print("[PASS] Weighted relevance calculation")


# ==========================================
# Create Personalized Activity Profile
# ==========================================

def create_preference_profile():

    activity_profile = create_activity_profile()

    experience_profile = (
        personalize_learning_activities_by_experience(
            activity_profile
        )
    )

    return (
        personalize_learning_activities_by_preference(
            experience_profile
        )
    )


# ==========================================
# Test Complete Relevance Analysis
# ==========================================

def test_learning_relevance_analysis():

    profile = create_preference_profile()

    profile["developer_profile"][
        "learning_objectives"
    ] = [
        "Learn Matplotlib visualization",
        "Understand data analysis notebooks"
    ]

    profile["developer_profile"][
        "assigned_task"
    ] = "Learn Matplotlib visualization"

    original_snapshot = deepcopy(profile)

    result = analyze_learning_activity_relevances(
        profile
    )

    assert result["validation"]["is_valid"]

    assert result["status"] == "relevance_analyzed"

    print("[PASS] Learning relevance analysis")

    # Verify original input preservation.

    assert profile == original_snapshot

    print("[PASS] Original profile preservation")

    # Verify activity order preservation.

    assert [

        activity["activity_id"]

        for activity in profile["activities"]

    ] == [

        activity["activity_id"]

        for activity in result["activities"]
    ]

    print("[PASS] Original activity order preservation")

    # Verify learning duration preservation.

    assert result["summary"][
        "total_estimated_minutes"
    ] == profile["summary"][
        "total_estimated_minutes"
    ]

    print("[PASS] Learning duration preservation")

    # Find Matplotlib and NumPy activities.

    matplotlib_activity = next(

        activity

        for activity in result["activities"]

        if activity["activity_type"] == "technology_learning"

        and "Matplotlib" in activity["technologies"]
    )

    numpy_activity = next(

        activity

        for activity in result["activities"]

        if activity["activity_type"] == "technology_review"

        and "NumPy" in activity["technologies"]
    )

    assert matplotlib_activity[
        "task_relevance_score"
    ] > numpy_activity[
        "task_relevance_score"
    ]

    print("[PASS] Assigned task relevance differentiation")

    # Verify combined relevance formula.

    for activity in result["activities"]:

        expected_score = round(

            activity["objective_relevance_score"] * 0.40

            + activity["task_relevance_score"] * 0.60,

            2
        )

        assert activity[
            "combined_relevance_score"
        ] == expected_score

    print("[PASS] Combined relevance calculation")

    # Verify ranking.

    ranking = result["relevance_analysis"][
        "relevance_ranking"
    ]

    scores = [

        activity["combined_relevance_score"]

        for activity in ranking
    ]

    assert scores == sorted(
        scores,
        reverse=True
    )

    print("[PASS] Relevance ranking")

    # Test without assigned task.

    objective_only_profile = deepcopy(profile)

    objective_only_profile["developer_profile"][
        "assigned_task"
    ] = None

    objective_only_result = (
        analyze_learning_activity_relevances(
            objective_only_profile
        )
    )

    for activity in objective_only_result["activities"]:

        assert activity["task_relevance_score"] is None

        assert activity[
            "combined_relevance_score"
        ] == activity[
            "objective_relevance_score"
        ]

        assert activity[
            "relevance_scoring_mode"
        ] == "objectives_only"

    print("[PASS] Objective-only relevance analysis")

    # Verify JSON serialization.

    json.dumps(
        result,
        allow_nan=False
    )

    print("[PASS] JSON serialization")

    # Display final results.

    print("\nLEARNING RELEVANCE SUMMARY")

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    print("\nRELEVANCE RANKING")

    for activity in ranking:

        print(
            activity["relevance_rank"],
            "|",
            activity["title"],
            "|",
            activity["combined_relevance_score"],
            "|",
            activity["relevance_level"]
        )

    print("\nMATPLOTLIB RELEVANCE DETAILS")

    print(
        json.dumps(
            matplotlib_activity["relevance_evidence"],
            indent=4
        )
    )

    return result


if __name__ == "__main__":

    print("=" * 60)

    print("LEARNING RELEVANCE ANALYZER TEST")

    print("=" * 60)

    test_keyword_normalization()

    test_relevance_calculation()

    test_learning_relevance_analysis()

    print("\n" + "=" * 60)

    print(
        "ALL LEARNING RELEVANCE ANALYSIS TESTS PASSED"
    )

    print("=" * 60)
