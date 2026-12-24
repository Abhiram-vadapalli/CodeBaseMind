
from backend.services.architecture_analysis_service import (
    get_repository_architecture_profile
)

from backend.analysis.file_importance_scorer import (
    score_repository_files
)

from backend.analysis.file_priority_classifier import (
    classify_repository_files,
    PRIORITY_LEVELS
)


REPOSITORY_ID = "repo_49e00ae59f8e4aa4bdad330ea64068d4"


def test_file_priority_classifier():

    print("=" * 60)
    print("FILE PRIORITY CLASSIFICATION TEST")
    print("=" * 60)

    # ======================================
    # Load Architecture Profile
    # ======================================

    architecture_profile = (
        get_repository_architecture_profile(
            REPOSITORY_ID
        )
    )

    # ======================================
    # Generate File Importance Scores
    # ======================================

    scoring_profile = score_repository_files(
        architecture_profile
    )

    # ======================================
    # Classify Repository Files
    # ======================================

    result = classify_repository_files(
        scoring_profile
    )

    print("\nSUMMARY")

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    print("\nPRIORITY DISTRIBUTION")

    for priority, count in result[
        "priority_distribution"
    ].items():

        print(f"{priority}: {count}")

    # ======================================
    # Print Recommendations
    # ======================================

    print("\nFILE RECOMMENDATIONS")

    for file in result["recommendations"]:

        print("\n" + "-" * 50)

        print(
            "Recommendation order:",
            file["recommendation_order"]
        )

        print("File:", file["file_path"])

        print("Priority:", file["priority"])

        print(
            "Importance score:",
            file["importance_score"]
        )

        print(
            "Relative importance:",
            file["relative_importance"]
        )

        print(
            "Estimated review time:",
            file["estimated_review_minutes"],
            "minutes"
        )

        print(
            "Priority reason:",
            file["priority_reason"]
        )

        print("\nLearning objectives:")

        for objective in file[
            "learning_objectives"
        ]:

            print("  -", objective)

    # ======================================
    # Basic Validation
    # ======================================

    recommendations = result[
        "recommendations"
    ]

    assert result["repository_id"] == REPOSITORY_ID

    assert len(recommendations) == len(
        scoring_profile["ranked_files"]
    )

    print("\n[PASS] Recommendation generation")

    assert all(
        file["priority"] in PRIORITY_LEVELS
        for file in recommendations
    )

    print("[PASS] Priority classification")

    assert sum(
        result["priority_distribution"].values()
    ) == len(recommendations)

    print("[PASS] Priority distribution")

    levels = [
        file["priority_level"]
        for file in recommendations
    ]

    assert levels == sorted(levels)

    print("[PASS] Priority-based ordering")

    assert all(
        file["learning_objectives"]
        and file["priority_reason"]
        for file in recommendations
    )

    print("[PASS] Learning objective generation")

    assert all(
        0 < file["estimated_review_minutes"] <= 60
        for file in recommendations
    )

    print("[PASS] Review time estimation")

    assert all(
        0 <= file["relative_importance"] <= 100
        for file in recommendations
    )

    print("[PASS] Relative importance boundaries")

    # Validate primary notebook classification.

    primary_notebook = result[
        "summary"
    ]["primary_notebook"]

    assert primary_notebook is not None

    primary_file = next(
        file
        for file in recommendations
        if file["file_path"] == primary_notebook
    )

    assert primary_file["priority"] == "essential"

    print("[PASS] Primary notebook prioritization")

    # Validate dataset classification.

    datasets = [
        file
        for file in recommendations
        if file["category"] == "data"
    ]

    assert datasets

    assert all(
        file["priority"] == "supporting"
        for file in datasets
    )

    print("[PASS] Supporting dataset classification")

    # Validate total review time.

    assert result["summary"][
        "estimated_total_review_minutes"
    ] == sum(
        file["estimated_review_minutes"]
        for file in recommendations
    )

    print("[PASS] Review time aggregation")

    # Validate empty repository handling.

    empty_result = classify_repository_files({
        "repository_id": "test",
        "ranked_files": []
    })

    assert empty_result["recommendations"] == []

    assert empty_result["warnings"]

    print("[PASS] Empty repository handling")

    print("\n" + "=" * 60)

    print(
        "ALL FILE PRIORITY CLASSIFICATION TESTS PASSED"
    )

    print("=" * 60)


if __name__ == "__main__":

    test_file_priority_classifier()
