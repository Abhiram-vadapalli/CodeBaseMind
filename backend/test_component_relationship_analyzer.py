
import json

from backend.analysis.repository_structure_analyzer import (
    analyze_repository_structure
)

from backend.analysis.application_layer_detector import (
    identify_application_layers
)

from backend.analysis.component_relationship_analyzer import (
    analyze_component_relationships
)


def test_component_relationship_analyzer():

    print("=" * 60)
    print("COMPONENT RELATIONSHIP ANALYSIS TEST")
    print("=" * 60)

    # ======================================
    # Sample Repository
    # ======================================

    sample_files = [
        "backend/main.py",
        "backend/api/routes.py",
        "backend/services/rag_service.py",
        "backend/retrieval/search.py",
        "backend/generation/llm.py",
        "backend/database/connection.py",
        "backend/utils/helpers.py",
        "backend/utils/unused.py"
    ]

    structure_profile = (
        analyze_repository_structure(
            sample_files
        )
    )

    layer_profile = (
        identify_application_layers(
            structure_profile,
            {"technologies": []}
        )
    )

    # ======================================
    # Sample Dependency Graph
    # ======================================

    dependency_profile = {
        "edges": [

            {
                "source": "backend/main.py",
                "target": "backend/api/routes.py",
                "relationship": "imports"
            },

            {
                "source": "backend/api/routes.py",
                "target": (
                    "backend/services/rag_service.py"
                ),
                "relationship": "imports"
            },

            {
                "source": (
                    "backend/services/rag_service.py"
                ),
                "target": (
                    "backend/retrieval/search.py"
                ),
                "relationship": "imports"
            },

            {
                "source": (
                    "backend/services/rag_service.py"
                ),
                "target": (
                    "backend/retrieval/search.py::search"
                ),
                "relationship": "calls"
            },

            {
                "source": (
                    "backend/services/rag_service.py"
                ),
                "target": (
                    "backend/generation/llm.py"
                ),
                "relationship": "imports"
            },

            {
                "source": (
                    "backend/retrieval/search.py"
                ),
                "target": (
                    "backend/database/connection.py"
                ),
                "relationship": "imports"
            },

            {
                "source": (
                    "backend/generation/llm.py"
                ),
                "target": (
                    "backend/utils/helpers.py"
                ),
                "relationship": "imports"
            },

            {
                "source": (
                    "backend/retrieval/search.py"
                ),
                "target": (
                    "backend/retrieval/search.py::search"
                ),
                "relationship": "defines"
            }
        ]
    }

    # ======================================
    # Execute Analysis
    # ======================================

    result = analyze_component_relationships(
        structure_profile,
        layer_profile,
        dependency_profile
    )

    print("\nSUMMARY")

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    print("\nMODULE RELATIONSHIPS")

    for relationship in result[
        "module_relationships"
    ]:

        print(
            f"{relationship['source_file']} "
            f"-> {relationship['target_file']}"
        )

    print("\nLAYER RELATIONSHIPS")

    for relationship in result[
        "layer_relationships"
    ]:

        print(
            f"{relationship['source_layer']} "
            f"-> {relationship['target_layer']}"
        )

    print("\nMOST CONNECTED MODULES")

    for module in result[
        "most_connected_modules"
    ]:

        print(
            f"{module['file_path']} | "
            f"Connectivity: "
            f"{module['connectivity_score']}"
        )

    print("\nFOUNDATIONAL MODULES")

    for module in result[
        "foundational_modules"
    ]:

        print("-", module["file_path"])

    print("\nISOLATED MODULES")

    print(json.dumps(
        result["isolated_modules"],
        indent=4
    ))

    # ======================================
    # Basic Validation
    # ======================================

    summary = result["summary"]

    assert summary["total_modules"] == 8

    assert summary[
        "total_module_relationships"
    ] == 6

    assert summary[
        "total_layer_relationships"
    ] == 6

    assert summary[
        "total_connected_modules"
    ] == 7

    assert summary[
        "total_isolated_modules"
    ] == 1

    assert summary[
        "total_foundational_candidates"
    ] == 2

    assert summary[
        "total_circular_dependency_groups"
    ] == 0

    assert summary[
        "skipped_relationships"
    ] == 1

    assert result["isolated_modules"] == [
        "backend/utils/unused.py"
    ]

    assert result[
        "most_connected_modules"
    ][0]["file_path"] == (
        "backend/services/rag_service.py"
    )

    # Validate merged relationship evidence

    merged_relationship = next(
        relationship
        for relationship in result[
            "module_relationships"
        ]
        if relationship["source_file"] == (
            "backend/services/rag_service.py"
        )
        and relationship["target_file"] == (
            "backend/retrieval/search.py"
        )
    )

    assert merged_relationship[
        "relationship_types"
    ] == ["calls", "imports"]

    assert merged_relationship[
        "evidence_count"
    ] == 2

    print("\n[PASS] Module relationship analysis")
    print("[PASS] Layer relationship analysis")
    print("[PASS] Connectivity calculation")
    print("[PASS] Foundational module identification")
    print("[PASS] Isolated module identification")
    print("[PASS] Relationship deduplication")

    # ======================================
    # Test Circular Dependencies
    # ======================================

    circular_profile = {
        "edges": dependency_profile["edges"] + [
            {
                "source": (
                    "backend/database/connection.py"
                ),
                "target": (
                    "backend/services/rag_service.py"
                ),
                "relationship": "imports"
            }
        ]
    }

    circular_result = (
        analyze_component_relationships(
            structure_profile,
            layer_profile,
            circular_profile
        )
    )

    assert circular_result[
        "summary"
    ]["total_circular_dependency_groups"] == 1

    assert circular_result[
        "circular_dependencies"
    ][0]["total_modules"] == 3

    print("[PASS] Circular dependency detection")

    # ======================================
    # Test Missing Dependency Graph
    # ======================================

    missing_result = (
        analyze_component_relationships(
            structure_profile,
            layer_profile,
            None
        )
    )

    assert missing_result[
        "summary"
    ]["dependency_graph_available"] is False

    assert missing_result[
        "summary"
    ]["total_module_relationships"] == 0

    assert missing_result["warnings"]

    print("[PASS] Missing dependency graph handling")

    print("\n" + "=" * 60)

    print(
        "ALL COMPONENT RELATIONSHIP TESTS PASSED"
    )

    print("=" * 60)


if __name__ == "__main__":

    test_component_relationship_analyzer()
