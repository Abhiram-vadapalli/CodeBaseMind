
import json

from backend.analysis.repository_structure_analyzer import (
    analyze_repository_structure
)


def test_repository_structure_analyzer():

    print("=" * 60)
    print("REPOSITORY STRUCTURE ANALYSIS TEST")
    print("=" * 60)

    sample_files = [
        "backend/main.py",
        "backend/api/routes.py",
        "backend/services/user_service.py",
        "backend/database/models.py",
        "frontend/src/App.jsx",
        "frontend/src/components/Navbar.jsx",
        "frontend/package.json",
        "tests/test_api.py",
        "data/customers.csv",
        "notebooks/analysis.ipynb",
        "models/classifier.pkl",
        "docs/architecture.md",
        "assets/logo.png",
        ".github/workflows/ci.yml",
        "Dockerfile",
        "requirements.txt",
        "README.md",
        "config.yaml"
    ]

    result = analyze_repository_structure(
        sample_files
    )

    print("\nSTRUCTURE SUMMARY")

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    print("\nTOP LEVEL DIRECTORIES")

    for directory in result[
        "top_level_directories"
    ]:

        print("-", directory)

    print("\nROOT FILES")

    for file_path in result["root_files"]:

        print("-", file_path)

    print("\nFILE CATEGORY DISTRIBUTION")

    print(json.dumps(
        result["file_category_distribution"],
        indent=4
    ))

    print("\nDIRECTORY STATISTICS")

    for directory in result[
        "directory_statistics"
    ]:

        print(
            f"{directory['directory_path']} | "
            f"Total files: "
            f"{directory['total_files']} | "
            f"Direct files: "
            f"{directory['direct_files']}"
        )

    # ======================================
    # Basic Validation
    # ======================================

    assert result["summary"]["total_files"] == 18

    assert result[
        "summary"
    ]["total_directories"] == 15

    assert result[
        "summary"
    ]["total_root_files"] == 4

    assert result[
        "summary"
    ]["total_top_level_directories"] == 9

    assert result[
        "summary"
    ]["maximum_directory_depth"] == 3

    expected_categories = {
        "source_code": 6,
        "dependency": 2,
        "test": 1,
        "data": 1,
        "notebook": 1,
        "model_artifact": 1,
        "documentation": 2,
        "asset": 1,
        "infrastructure": 2,
        "configuration": 1
    }

    assert result[
        "file_category_distribution"
    ] == expected_categories

    backend = next(
        directory
        for directory in result[
            "directory_statistics"
        ]
        if directory["directory_path"] == "backend"
    )

    assert backend["total_files"] == 4

    assert backend["direct_files"] == 1

    assert result[
        "directory_tree"
    ]["type"] == "directory"

    # Check duplicate and invalid paths

    validation_result = (
        analyze_repository_structure([
            "main.py",
            "main.py",
            "../outside.py",
            "/absolute.py"
        ])
    )

    assert validation_result[
        "summary"
    ]["total_files"] == 1

    assert validation_result[
        "summary"
    ]["skipped_paths"] == 2

    print("\n[PASS] Repository file classification")
    print("[PASS] Directory hierarchy generation")
    print("[PASS] Root file identification")
    print("[PASS] Directory statistics")
    print("[PASS] Directory depth calculation")
    print("[PASS] Duplicate path exclusion")
    print("[PASS] Invalid path exclusion")

    print("\n" + "=" * 60)

    print("ALL REPOSITORY STRUCTURE TESTS PASSED")

    print("=" * 60)


if __name__ == "__main__":

    test_repository_structure_analyzer()
