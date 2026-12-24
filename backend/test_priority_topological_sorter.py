
import networkx as nx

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
    priority_topological_sort,
    validate_learning_order,
    generate_priority_learning_order
)


REPOSITORY_ID = "repo_49e00ae59f8e4aa4bdad330ea64068d4"


# ==========================================
# Test Actual Repository
# ==========================================

def test_actual_repository():

    architecture_profile = (
        get_repository_architecture_profile(
            REPOSITORY_ID
        )
    )

    important_file_profile = (
        get_repository_important_file_profile(
            REPOSITORY_ID
        )
    )

    original_graph = (
        build_learning_dependency_graph(
            architecture_profile,
            important_file_profile
        )
    )

    condensed_graph = (
        condense_learning_dependency_graph(
            original_graph
        )
    )

    result = generate_priority_learning_order(
        condensed_graph
    )

    print("\nACTUAL REPOSITORY SUMMARY")

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    assert result["validation"]["is_valid"]

    print("\n[PASS] Actual repository learning order")

    assert result["summary"][
        "total_learning_files"
    ] == original_graph.number_of_nodes()

    print("[PASS] Learning file accounting")

    actual_files = [

        file["file_path"]

        for file in result[
            "file_learning_sequence"
        ]
    ]

    assert set(actual_files) == set(
        original_graph.nodes()
    )

    assert len(actual_files) == len(
        set(actual_files)
    )

    print("[PASS] File preservation without duplicates")

    assert result["summary"][
        "estimated_total_review_minutes"
    ] == sum(
        file["estimated_review_minutes"]
        for file in result[
            "file_learning_sequence"
        ]
    )

    print("[PASS] Review time aggregation")

    print("\nFILE LEARNING SEQUENCE")

    for file in result[
        "file_learning_sequence"
    ]:

        print(
            f"{file['learning_position']}. "
            f"{file['file_path']} | "
            f"{file['priority']} | "
            f"{file['estimated_review_minutes']} min"
        )

    print("\nWARNINGS")

    for warning in result["warnings"]:

        print("-", warning)


# ==========================================
# Create Synthetic Learning Graph
# ==========================================

def create_synthetic_graph():

    graph = nx.DiGraph()

    graph.graph["repository_id"] = (
        "synthetic_test"
    )

    graph.graph[
        "dependency_graph_available"
    ] = True

    files = [

        ("README.md", 1, 35, 10),

        ("config.py", 3, 25, 10),

        ("search.py", 2, 60, 25),

        ("rag_service.py", 1, 80, 30),

        ("main.py", 1, 90, 20)
    ]

    priority_mapping = {
        1: "essential",
        2: "recommended",
        3: "supporting",
        4: "optional"
    }

    for path, priority, score, minutes in files:

        graph.add_node(

            path,

            file_name=path,

            category=(
                "documentation"
                if path == "README.md"
                else "source_code"
            ),

            layer_id="unclassified",

            priority=priority_mapping[
                priority
            ],

            priority_level=priority,

            importance_score=score,

            estimated_review_minutes=minutes,

            learning_objectives=[
                "Understand file responsibilities."
            ]
        )

    edges = [

        ("config.py", "search.py"),

        ("search.py", "rag_service.py"),

        ("rag_service.py", "main.py")
    ]

    for source, target in edges:

        graph.add_edge(

            source,

            target,

            relationship="learn_before",

            relationship_types=["imports"],

            evidence_count=1
        )

    return graph


# ==========================================
# Test Priority-Aware Ordering
# ==========================================

def test_priority_ordering():

    original_graph = (
        create_synthetic_graph()
    )

    graph = condense_learning_dependency_graph(
        original_graph
    )

    result = generate_priority_learning_order(
        graph
    )

    actual_order = [

        file["file_path"]

        for file in result[
            "file_learning_sequence"
        ]
    ]

    expected_order = [

        "README.md",

        "config.py",

        "search.py",

        "rag_service.py",

        "main.py"
    ]

    assert actual_order == expected_order

    print("\n[PASS] Priority-aware topological ordering")

    assert actual_order.index(
        "config.py"
    ) < actual_order.index(
        "main.py"
    )

    print("[PASS] Prerequisites override file priority")

    assert result["summary"][
        "estimated_total_review_minutes"
    ] == 95

    print("[PASS] Synthetic review time calculation")

    assert result["validation"][
        "total_dependency_violations"
    ] == 0

    print("[PASS] Dependency order validation")

    # Verify deterministic results.

    first_order = priority_topological_sort(
        graph
    )

    second_order = priority_topological_sort(
        graph
    )

    assert first_order == second_order

    print("[PASS] Deterministic ordering")

    # Reverse the valid order to create
    # dependency violations.

    invalid_order = list(
        reversed(first_order)
    )

    invalid_result = validate_learning_order(
        graph,
        invalid_order
    )

    assert not invalid_result["is_valid"]

    assert invalid_result[
        "total_dependency_violations"
    ] > 0

    print("[PASS] Invalid ordering detection")

    print("\nSYNTHETIC LEARNING SEQUENCE")

    for position, file in enumerate(
        actual_order,
        start=1
    ):

        print(f"{position}. {file}")


# ==========================================
# Test Circular Group Ordering
# ==========================================

def test_circular_group_ordering():

    original_graph = (
        create_synthetic_graph()
    )

    # Create a cycle between search
    # and rag_service.

    original_graph.add_edge(

        "rag_service.py",

        "search.py",

        relationship="learn_before",

        relationship_types=["imports"],

        evidence_count=1
    )

    graph = condense_learning_dependency_graph(
        original_graph
    )

    result = generate_priority_learning_order(
        graph
    )

    assert result["summary"][
        "total_circular_groups"
    ] == 1

    assert result["summary"][
        "total_learning_files"
    ] == 5

    assert result["summary"][
        "total_learning_groups"
    ] == 4

    assert result["validation"]["is_valid"]

    circular_files = [

        file

        for file in result[
            "file_learning_sequence"
        ]

        if file[
            "is_circular_group_member"
        ]
    ]

    assert {
        file["file_path"]
        for file in circular_files
    } == {
        "search.py",
        "rag_service.py"
    }

    assert len({
        file["group_id"]
        for file in circular_files
    }) == 1

    positions = sorted(
        file["learning_position"]
        for file in circular_files
    )

    assert positions[1] - positions[0] == 1

    print("[PASS] Circular learning group ordering")


# ==========================================
# Test Uncondensed Circular Graph
# ==========================================

def test_invalid_circular_graph():

    graph = nx.DiGraph()

    graph.add_edge("a", "b")

    graph.add_edge("b", "a")

    try:

        priority_topological_sort(graph)

    except ValueError:

        print("[PASS] Uncondensed circular graph rejection")

    else:

        raise AssertionError(
            "Circular graph was incorrectly accepted."
        )


# ==========================================
# Test Empty Graph
# ==========================================

def test_empty_graph():

    graph = nx.DiGraph()

    result = generate_priority_learning_order(
        graph
    )

    assert result[
        "learning_group_order"
    ] == []

    assert result[
        "file_learning_sequence"
    ] == []

    assert result["validation"]["is_valid"]

    print("[PASS] Empty graph handling")


# ==========================================
# Execute Tests
# ==========================================

if __name__ == "__main__":

    print("=" * 60)

    print("PRIORITY TOPOLOGICAL SORTING TEST")

    print("=" * 60)

    test_actual_repository()

    test_priority_ordering()

    test_circular_group_ordering()

    test_invalid_circular_graph()

    test_empty_graph()

    print("\n" + "=" * 60)

    print(
        "ALL PRIORITY TOPOLOGICAL SORTING TESTS PASSED"
    )

    print("=" * 60)

