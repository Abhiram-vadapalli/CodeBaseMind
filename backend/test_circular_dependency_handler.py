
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
    detect_circular_dependency_groups,
    condense_learning_dependency_graph,
    analyze_condensed_learning_graph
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

    original_graph = build_learning_dependency_graph(
        architecture_profile,
        important_file_profile
    )

    condensed_graph = (
        condense_learning_dependency_graph(
            original_graph
        )
    )

    result = analyze_condensed_learning_graph(
        condensed_graph
    )

    print("\nACTUAL REPOSITORY SUMMARY")

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    assert nx.is_directed_acyclic_graph(
        condensed_graph
    )

    print("\n[PASS] Actual repository condensation")

    assert set(
        result["file_to_group_mapping"]
    ) == set(
        original_graph.nodes()
    )

    print("[PASS] Actual repository file preservation")

    assert sum(
        group["total_files"]
        for group in result["learning_groups"]
    ) == original_graph.number_of_nodes()

    print("[PASS] Learning group accounting")


# ==========================================
# Test Synthetic Circular Dependencies
# ==========================================

def test_circular_dependencies():

    graph = nx.DiGraph()

    graph.graph["repository_id"] = (
        "synthetic_test"
    )

    graph.graph[
        "dependency_graph_available"
    ] = True

    test_files = [

        ("config.py", 3, 20, 10),

        ("module_a.py", 1, 65, 30),

        ("module_b.py", 2, 45, 20),

        ("module_c.py", 3, 25, 15),

        ("main.py", 1, 75, 25),

        ("unused.py", 4, 5, 10)
    ]

    priority_mapping = {
        1: "essential",
        2: "recommended",
        3: "supporting",
        4: "optional"
    }

    for path, priority, score, minutes in test_files:

        graph.add_node(

            path,

            file_name=path,

            category="source_code",

            layer_id="service",

            priority=priority_mapping[
                priority
            ],

            priority_level=priority,

            importance_score=score,

            estimated_review_minutes=minutes,

            learning_objectives=[
                "Understand module responsibilities."
            ]
        )

    edges = [

        ("config.py", "module_a.py"),

        ("module_a.py", "module_b.py"),

        ("module_b.py", "module_c.py"),

        ("module_c.py", "module_a.py"),

        ("module_c.py", "main.py")
    ]

    for source, target in edges:

        graph.add_edge(

            source,
            target,

            relationship="learn_before",

            relationship_types=["imports"],

            evidence_count=1
        )

    # ======================================
    # Validate Circular Dependency Detection
    # ======================================

    circular_groups = (
        detect_circular_dependency_groups(
            graph
        )
    )

    assert len(circular_groups) == 1

    assert set(
        circular_groups[0]["members"]
    ) == {
        "module_a.py",
        "module_b.py",
        "module_c.py"
    }

    print("\n[PASS] Circular dependency identification")

    # ======================================
    # Condense Graph
    # ======================================

    condensed = condense_learning_dependency_graph(
        graph
    )

    result = analyze_condensed_learning_graph(
        condensed
    )

    summary = result["summary"]

    assert summary["original_total_files"] == 6

    assert summary["total_learning_groups"] == 4

    assert summary["total_circular_groups"] == 1

    assert summary["total_single_file_groups"] == 3

    print("[PASS] Strongly connected component grouping")

    assert nx.is_directed_acyclic_graph(
        condensed
    )

    print("[PASS] Condensed graph is acyclic")

    # ======================================
    # Validate File-to-Group Mapping
    # ======================================

    mapping = result[
        "file_to_group_mapping"
    ]

    cycle_group_id = mapping[
        "module_a.py"
    ]

    assert mapping[
        "module_b.py"
    ] == cycle_group_id

    assert mapping[
        "module_c.py"
    ] == cycle_group_id

    assert len(mapping) == 6

    print("[PASS] File-to-group mapping")

    # ======================================
    # Validate External Dependencies
    # ======================================

    assert condensed.has_edge(
        mapping["config.py"],
        cycle_group_id
    )

    assert condensed.has_edge(
        cycle_group_id,
        mapping["main.py"]
    )

    assert condensed.number_of_edges() == 2

    print("[PASS] Cross-group dependency preservation")

    # ======================================
    # Validate Internal Cycle Evidence
    # ======================================

    cycle_group = condensed.nodes[
        cycle_group_id
    ]

    assert len(
        cycle_group["internal_relationships"]
    ) == 3

    assert summary[
        "internal_relationships_grouped"
    ] == 3

    print("[PASS] Internal cycle evidence preservation")

    # ======================================
    # Validate Group Metadata
    # ======================================

    assert cycle_group["priority"] == "essential"

    assert cycle_group["importance_score"] == 65

    assert cycle_group[
        "average_importance_score"
    ] == 45

    assert cycle_group[
        "estimated_review_minutes"
    ] == 65

    print("[PASS] Learning group metadata")

    # ======================================
    # Verify Original Graph Is Unchanged
    # ======================================

    assert graph.number_of_nodes() == 6

    assert graph.number_of_edges() == 5

    assert not nx.is_directed_acyclic_graph(
        graph
    )

    print("[PASS] Original graph preservation")

    print("\nSYNTHETIC REPOSITORY SUMMARY")

    for key, value in summary.items():

        print(f"{key}: {value}")


# ==========================================
# Test Empty Graph
# ==========================================

def test_empty_graph():

    graph = nx.DiGraph()

    condensed = (
        condense_learning_dependency_graph(
            graph
        )
    )

    result = analyze_condensed_learning_graph(
        condensed
    )

    assert result["summary"][
        "total_learning_groups"
    ] == 0

    assert result["summary"][
        "is_directed_acyclic_graph"
    ]

    print("\n[PASS] Empty graph handling")


# ==========================================
# Execute Tests
# ==========================================

if __name__ == "__main__":

    print("=" * 60)

    print("CIRCULAR DEPENDENCY HANDLER TEST")

    print("=" * 60)

    test_actual_repository()

    test_circular_dependencies()

    test_empty_graph()

    print("\n" + "=" * 60)

    print(
        "ALL CIRCULAR DEPENDENCY HANDLING TESTS PASSED"
    )

    print("=" * 60)
