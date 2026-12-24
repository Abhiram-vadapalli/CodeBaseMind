
from backend.services.architecture_analysis_service import (
    get_repository_architecture_profile
)

from backend.analysis.file_importance_scorer import (
    score_repository_files,
    SCORING_WEIGHTS
)


REPOSITORY_ID = "repo_49e00ae59f8e4aa4bdad330ea64068d4"


def test_file_importance_scorer():

    print("=" * 60)
    print("FILE IMPORTANCE SCORING TEST")
    print("=" * 60)

    architecture_profile = (
        get_repository_architecture_profile(
            REPOSITORY_ID
        )
    )

    result = score_repository_files(
        architecture_profile
    )

    print("\nSCORING WEIGHTS")

    for factor, weight in SCORING_WEIGHTS.items():

        print(f"{factor}: {weight}")

    print("\nSUMMARY")

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    print("\nRANKED REPOSITORY FILES")

    for file in result["ranked_files"]:

        print("\n" + "-" * 50)

        print("Rank:", file["rank"])

        print("File:", file["file_path"])

        print("Category:", file["category"])

        print("Layer:", file["layer_id"])

        print(
            "Importance score:",
            file["importance_score"]
        )

        print("\nScore breakdown:")

        for factor, score in file[
            "score_breakdown"
        ].items():

            print(f"  {factor}: {score}")

        print("\nReasons:")

        for reason in file["reasons"]:

            print("  -", reason)

    print("\nWARNINGS")

    for warning in result["warnings"]:

        print("-", warning)

    # ======================================
    # Basic Validation
    # ======================================

    ranked_files = result["ranked_files"]

    assert sum(SCORING_WEIGHTS.values()) == 100

    print("\n[PASS] Scoring weight validation")

    assert result["repository_id"] == REPOSITORY_ID

    assert len(ranked_files) > 0

    print("[PASS] Repository file scoring")

    assert all(
        0 <= file["importance_score"] <= 100
        for file in ranked_files
    )

    print("[PASS] Importance score boundaries")

    scores = [
        file["importance_score"]
        for file in ranked_files
    ]

    assert scores == sorted(
        scores,
        reverse=True
    )

    print("[PASS] Descending importance ranking")

    assert [
        file["rank"]
        for file in ranked_files
    ] == list(
        range(1, len(ranked_files) + 1)
    )

    print("[PASS] Ranking position assignment")

    for file in ranked_files:

        assert file["importance_score"] == round(
            sum(file["score_breakdown"].values()),
            2
        )

        assert file["reasons"]

    print("[PASS] Score breakdown and explanations")

    notebooks = [
        file
        for file in ranked_files
        if file["category"] == "notebook"
    ]

    assert len(notebooks) >= 2

    assert all(
        file["is_reading_point"]
        for file in notebooks
    )

    print("[PASS] Notebook importance evidence")

    summary = result["summary"]

    assert (
        summary["total_ranked_files"]
        + summary["total_excluded_files"]
        == summary["total_repository_files"]
    )

    print("[PASS] File accounting")

    print("\n" + "=" * 60)

    print("ALL FILE IMPORTANCE SCORING TESTS PASSED")

    print("=" * 60)


if __name__ == "__main__":

    test_file_importance_scorer()
