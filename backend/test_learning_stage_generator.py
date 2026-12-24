
from backend.services.architecture_analysis_service import (
    get_repository_architecture_profile
)

from backend.services.important_file_service import (
    get_repository_important_file_profile
)

from backend.analysis.learning_dependency_graph import (
    build_learning_dependency_graph
)

from backend.analysis.circular_dependency_handler import (
    condense_learning_dependency_graph
)

from backend.analysis.priority_topological_sorter import (
    generate_priority_learning_order
)

from backend.analysis.learning_stage_generator import (
    generate_learning_stages
)

from backend.test_priority_topological_sorter import (
    create_synthetic_graph
)


REPOSITORY_ID = "repo_49e00ae59f8e4aa4bdad330ea64068d4"


# ==========================================
# Test Actual Repository
# ==========================================

def test_actual_repository():

    architecture = (
        get_repository_architecture_profile(
            REPOSITORY_ID
        )
    )

    important_files = (
        get_repository_important_file_profile(
            REPOSITORY_ID
        )
    )

    graph = build_learning_dependency_graph(
        architecture,
        important_files
    )

    condensed = condense_learning_dependency_graph(
        graph
    )

    learning_order = generate_priority_learning_order(
        condensed
    )

    result = generate_learning_stages(
        learning_order,
        max_stage_minutes=120
    )

    print("\nACTUAL REPOSITORY SUMMARY")

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    assert result["validation"]["is_valid"]

    print("\n[PASS] Actual repository stage generation")

    assert result["summary"][
        "total_learning_files"
    ] == graph.number_of_nodes()

    print("[PASS] Learning file accounting")

    expected_files = [

        file["file_path"]

        for file in learning_order[
            "file_learning_sequence"
        ]
    ]

    actual_files = [

        file_path

        for stage in result["learning_stages"]

        for file_path in stage["file_paths"]
    ]

    assert expected_files == actual_files

    print("[PASS] Original learning sequence preservation")

    assert result["summary"][
        "estimated_total_review_minutes"
    ] == learning_order["summary"][
        "estimated_total_review_minutes"
    ]

    print("[PASS] Review time preservation")

    assert all(
        stage["learning_objectives"]
        and stage["completion_criteria"]
        for stage in result["learning_stages"]
    )

    print("[PASS] Stage objectives and completion criteria")

    print("\nLEARNING STAGES")

    for stage in result["learning_stages"]:

        print("\n" + "-" * 50)

        print(
            "Stage:",
            stage["stage_number"],
            stage["stage_name"]
        )

        print(
            "Review time:",
            stage["estimated_review_minutes"],
            "minutes"
        )

        print(
            "Prerequisite stages:",
            stage["prerequisite_stages"]
        )

        print("Files:")

        for path in stage["file_paths"]:

            print("  -", path)

        print("Learning objectives:")

        for objective in stage[
            "learning_objectives"
        ]:

            print("  -", objective)


# ==========================================
# Test Synthetic Learning Stages
# ==========================================

def test_synthetic_stages():

    graph = create_synthetic_graph()

    # Add realistic layer classifications
    # for stage generation.

    graph.nodes["config.py"].update(
        layer_id="configuration",
        category="configuration"
    )

    graph.nodes["search.py"][
        "layer_id"
    ] = "retrieval"

    graph.nodes["rag_service.py"][
        "layer_id"
    ] = "service"

    graph.nodes["main.py"][
        "layer_id"
    ] = "api"

    condensed = condense_learning_dependency_graph(
        graph
    )

    order = generate_priority_learning_order(
        condensed
    )

    result = generate_learning_stages(
        order,
        max_stage_minutes=120
    )

    stages = result["learning_stages"]

    expected_types = [
        "orientation",
        "foundation",
        "core",
        "integration"
    ]

    assert [
        stage["stage_type"]
        for stage in stages
    ] == expected_types

    print("\n[PASS] Learning stage classification")

    assert stages[2]["file_paths"] == [
        "search.py",
        "rag_service.py"
    ]

    print("[PASS] Consecutive group aggregation")

    assert stages[2][
        "estimated_review_minutes"
    ] == 55

    assert result["summary"][
        "estimated_total_review_minutes"
    ] == 95

    print("[PASS] Stage review time calculation")

    assert stages[2][
        "prerequisite_stages"
    ] == ["stage_002"]

    assert stages[3][
        "prerequisite_stages"
    ] == ["stage_003"]

    print("[PASS] Cross-stage prerequisite mapping")

    # Reduce target duration to force
    # the core stage to split.

    smaller_stages = generate_learning_stages(
        order,
        max_stage_minutes=40
    )

    assert smaller_stages["summary"][
        "total_learning_stages"
    ] == 5

    assert smaller_stages["validation"]["is_valid"]

    print("[PASS] Stage duration-based splitting")


# ==========================================
# Test Circular Group Preservation
# ==========================================

def test_circular_group_preservation():

    graph = create_synthetic_graph()

    graph.add_edge(

        "rag_service.py",

        "search.py",

        relationship="learn_before",

        relationship_types=["imports"],

        evidence_count=1
    )

    condensed = condense_learning_dependency_graph(
        graph
    )

    order = generate_priority_learning_order(
        condensed
    )

    result = generate_learning_stages(
        order,
        max_stage_minutes=40
    )

    circular_stages = [

        stage

        for stage in result["learning_stages"]

        if stage["circular_group_ids"]
    ]

    assert len(circular_stages) == 1

    stage = circular_stages[0]

    assert {
        "search.py",
        "rag_service.py"
    }.issubset(
        set(stage["file_paths"])
    )

    assert stage[
        "estimated_review_minutes"
    ] == 55

    assert stage["stage_id"] in result[
        "oversized_stage_ids"
    ]

    assert result["validation"]["is_valid"]

    print("[PASS] Circular group preservation")

    print("[PASS] Oversized stage handling")


# ==========================================
# Test Empty Learning Order
# ==========================================

def test_empty_learning_order():

    result = generate_learning_stages({

        "repository_id": "empty_test",

        "ordered_learning_groups": [],

        "validation": {
            "is_valid": True
        }
    })

    assert result["learning_stages"] == []

    assert result["validation"]["is_valid"]

    print("[PASS] Empty learning order handling")


# ==========================================
# Execute Tests
# ==========================================

if __name__ == "__main__":

    print("=" * 60)

    print("LEARNING STAGE GENERATION TEST")

    print("=" * 60)

    test_actual_repository()

    test_synthetic_stages()

    test_circular_group_preservation()

    test_empty_learning_order()

    print("\n" + "=" * 60)

    print(
        "ALL LEARNING STAGE GENERATION TESTS PASSED"
    )

    print("=" * 60)
