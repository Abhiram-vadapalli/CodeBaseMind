
import json

from backend.analysis.repository_structure_analyzer import (
    analyze_repository_structure
)

from backend.analysis.application_layer_detector import (
    identify_application_layers
)


def test_application_layer_detector():

    print("=" * 60)
    print("APPLICATION LAYER DETECTION TEST")
    print("=" * 60)

    # ======================================
    # Sample Repository Structure
    # ======================================

    sample_files = [
        "backend/main.py",
        "backend/api/routes.py",
        "backend/services/rag_services.py",
        "backend/database/connection.py",
        "backend/database/models.py",
        "backend/ingestion/file_loader.py",
        "backend/retrieval/hybrid_search.py",
        "backend/generation/groq_client.py",
        "backend/analysis/dependency_graph.py",
        "backend/schemas/developer_profile.py",
        "backend/config.py",
        "frontend/src/App.jsx",
        "frontend/src/components/Navbar.jsx",
        "frontend/package.json",
        "tests/test_api.py",
        "data/customers.csv",
        "notebooks/analysis.ipynb",
        "docs/architecture.md",
        "Dockerfile",
        "requirements.txt",
        "README.md",
        "backend/utils/helpers.py",
        "models/classifier.pkl"
    ]

    structure_profile = (
        analyze_repository_structure(
            sample_files
        )
    )

    # ======================================
    # Sample Technology Profile
    # ======================================

    technology_profile = {
        "status": "completed",

        "technologies": [

            {
                "name": "FastAPI",
                "evidence": [
                    {
                        "source_file": (
                            "backend/api/routes.py"
                        )
                    }
                ]
            },

            {
                "name": "Groq",
                "evidence": [
                    {
                        "source_file": (
                            "backend/generation/"
                            "groq_client.py"
                        )
                    }
                ]
            },

            {
                "name": "ChromaDB",
                "evidence": [
                    {
                        "source_file": (
                            "backend/retrieval/"
                            "hybrid_search.py"
                        )
                    }
                ]
            },

            {
                "name": "SQLAlchemy",
                "evidence": [
                    {
                        "source_file": (
                            "backend/database/"
                            "connection.py"
                        )
                    }
                ]
            },

            {
                "name": "React",
                "evidence": [
                    {
                        "source_file": (
                            "frontend/src/App.jsx"
                        )
                    },
                    {
                        "source_file": (
                            "frontend/src/components/"
                            "Navbar.jsx"
                        )
                    }
                ]
            }
        ]
    }

    # ======================================
    # Execute Layer Detection
    # ======================================

    result = identify_application_layers(
        structure_profile,
        technology_profile
    )

    print("\nSUMMARY")

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    print("\nDETECTED APPLICATION LAYERS")

    for layer in result["application_layers"]:

        print(f"\n{layer['name']}")

        print(
            f"Responsibility: "
            f"{layer['responsibility']}"
        )

        print(
            f"Total files: {layer['total_files']}"
        )

        print(
            f"Technologies: "
            f"{layer['technologies']}"
        )

        for file in layer["files"]:

            print(f"  - {file['file_path']}")

    print("\nLAYER DISTRIBUTION")

    print(json.dumps(
        result["layer_distribution"],
        indent=4
    ))

    print("\nUNCLASSIFIED FILES")

    for file in result["unclassified_files"]:

        print("-", file["file_path"])

    # ======================================
    # Basic Validation
    # ======================================

    assert result[
        "summary"
    ]["total_files_analyzed"] == 23

    assert result[
        "summary"
    ]["total_layers_detected"] == 18

    assert result[
        "summary"
    ]["total_classified_files"] == 22

    assert result[
        "summary"
    ]["total_unclassified_files"] == 1

    assert result[
        "summary"
    ]["classification_coverage"] == 95.65

    mapping = result["file_layer_mapping"]

    assert mapping[
        "backend/api/routes.py"
    ] == "api"

    assert mapping[
        "backend/services/rag_services.py"
    ] == "service"

    assert mapping[
        "backend/database/connection.py"
    ] == "database"

    assert mapping[
        "backend/database/models.py"
    ] == "model"

    assert mapping[
        "backend/retrieval/hybrid_search.py"
    ] == "retrieval"

    assert mapping[
        "backend/generation/groq_client.py"
    ] == "generation"

    assert mapping[
        "frontend/src/App.jsx"
    ] == "presentation"

    assert mapping[
        "tests/test_api.py"
    ] == "testing"

    assert mapping[
        "models/classifier.pkl"
    ] == "machine_learning"

    # ======================================
    # Validate Technology Association
    # ======================================

    layers = {
        layer["layer_id"]: layer
        for layer in result["application_layers"]
    }

    assert "FastAPI" in layers[
        "api"
    ]["technologies"]

    assert "Groq" in layers[
        "generation"
    ]["technologies"]

    assert "ChromaDB" in layers[
        "retrieval"
    ]["technologies"]

    assert "React" in layers[
        "presentation"
    ]["technologies"]

    assert layers[
        "presentation"
    ]["total_technologies"] == 1

    assert result["unclassified_files"][0][
        "file_path"
    ] == "backend/main.py"

    # ======================================
    # Validate Detection Priority
    # ======================================

    priority_structure = (
        analyze_repository_structure([
            "backend/api/tests/test_routes.py",
            "frontend/src/utils/helper.js"
        ])
    )

    priority_result = (
        identify_application_layers(
            priority_structure,
            {"technologies": []}
        )
    )

    priority_mapping = priority_result[
        "file_layer_mapping"
    ]

    assert priority_mapping[
        "backend/api/tests/test_routes.py"
    ] == "testing"

    assert priority_mapping[
        "frontend/src/utils/helper.js"
    ] == "utility"

    print("\n[PASS] Application layer identification")
    print("[PASS] File-to-layer mapping")
    print("[PASS] Layer responsibility assignment")
    print("[PASS] Technology association")
    print("[PASS] Technology deduplication")
    print("[PASS] Classification coverage")
    print("[PASS] Unclassified file handling")
    print("[PASS] Detection priority")

    print("\n" + "=" * 60)

    print("ALL APPLICATION LAYER TESTS PASSED")

    print("=" * 60)


if __name__ == "__main__":

    test_application_layer_detector()
