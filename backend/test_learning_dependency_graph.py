
import networkx as nx

from backend.services.architecture_analysis_service import (
    get_repository_architecture_profile
)

from backend.services.important_file_service import (
    get_repository_important_file_profile
)

from backend.analysis.learning_dependency_graph import (
    build_learning_dependency_graph,
    analyze_learning_dependency_graph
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

    graph = build_learning_dependency_graph(
        architecture_profile,
        important_file_profile
    )

    result = analyze_learning_dependency_graph(
        graph
    )

    print("\nACTUAL REPOSITORY SUMMARY")

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    assert isinstance(
        graph,
        nx.DiGraph
    )

    assert result["repository_id"] == REPOSITORY_ID

    assert graph.number_of_nodes() == len(
        important_file_profile["recommendations"]
    )

    print("\n[PASS] Actual repository graph construction")

    assert sum(
        result["node_type_distribution"].values()
    ) == graph.number_of_nodes()

    print("[PASS] Learning node accounting")

    for node in result["learning_nodes"]:

        assert node["learning_objectives"]

        assert node["estimated_review_minutes"] > 0

    print("[PASS] File recommendation metadata")

    print("\nLEARNING NODES")

    for node in result["learning_nodes"]:

        print(
            f"{node['file_path']} | "
            f"{node['learning_node_type']} | "
            f"{node['priority']}"
        )

    print("\nWARNINGS")

    for warning in result["warnings"]:

        print("-", warning)


# ==========================================
# Create Synthetic File Recommendation
# ==========================================

def create_test_file(
    file_path: str,
    order: int
) -> dict:

    return {

        "file_path": file_path,

        "file_name": file_path.split("/")[-1],

        "category": "source_code",

        "layer_id": "service",

        "priority": "recommended",

        "priority_level": 2,

        "importance_score": 40,

        "recommendation_order": order,

        "estimated_review_minutes": 20,

        "learning_objectives": [
            "Understand the module responsibilities."
        ]
    }


# ==========================================
# Test Dependency Direction
# ==========================================

def test_dependency_direction():

    architecture_profile = {

        "repository_id": "synthetic_test",

        "generated_at": "test_snapshot",

        "component_relationships": {

            "summary": {
                "dependency_graph_available": True
            },

            "module_relationships": [

                {
                    "source_file": "rag.py",
                    "target_file": "search.py",
                    "relationship_types": ["imports"],
                    "evidence_count": 1
                },

                {
                    "source_file": "search.py",
                    "target_file": "config.py",
                    "relationship_types": ["imports"],
                    "evidence_count": 1
                }
            ]
        }
    }

    important_file_profile = {

        "repository_id": "synthetic_test",

        "architecture_profile_generated_at": (
            "test_snapshot"
        ),

        "recommendations": [

            create_test_file("rag.py", 1),

            create_test_file("search.py", 2),

            create_test_file("config.py", 3),

            create_test_file("unused.py", 4)
        ]
    }

    graph = build_learning_dependency_graph(
        architecture_profile,
        important_file_profile
    )

    result = analyze_learning_dependency_graph(
        graph
    )

    assert graph.number_of_nodes() == 4

    assert graph.number_of_edges() == 2

    assert graph.has_edge(
        "config.py",
        "search.py"
    )

    assert graph.has_edge(
        "search.py",
        "rag.py"
    )

    assert not graph.has_edge(
        "rag.py",
        "search.py"
    )

    print("\n[PASS] Dependency direction reversal")

    node_mapping = {

        node["file_path"]: node

        for node in result["learning_nodes"]
    }

    assert node_mapping["config.py"][
        "learning_node_type"
    ] == "foundational"

    assert node_mapping["search.py"][
        "learning_node_type"
    ] == "intermediate"

    assert node_mapping["rag.py"][
        "learning_node_type"
    ] == "dependent"

    assert node_mapping["unused.py"][
        "learning_node_type"
    ] == "independent"

    print("[PASS] Learning node classification")

    assert result["summary"][
        "is_directed_acyclic_graph"
    ]

    print("[PASS] Acyclic graph detection")

    # Introduce a circular dependency.

    graph.add_edge(
        "rag.py",
        "config.py",
        relationship_types=["imports"],
        evidence_count=1,
        relationship="learn_before"
    )

    circular_result = (
        analyze_learning_dependency_graph(
            graph
        )
    )

    assert circular_result["summary"][
        "has_circular_dependencies"
    ]

    print("[PASS] Circular dependency detection")


# ==========================================
# Execute Tests
# ==========================================

if __name__ == "__main__":

    print("=" * 60)
    print("LEARNING DEPENDENCY GRAPH TEST")
    print("=" * 60)

    test_actual_repository()

    test_dependency_direction()

    print("\n" + "=" * 60)

    print(
        "ALL LEARNING DEPENDENCY GRAPH TESTS PASSED"
    )

    print("=" * 60)
