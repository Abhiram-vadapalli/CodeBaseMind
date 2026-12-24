
from backend.analysis.repository_structure_analyzer import (
    analyze_repository_structure
)

from backend.analysis.architecture_pattern_detector import (
    detect_architecture_patterns
)


def create_technology_profile(
    technology_names: list[str]
) -> dict:

    return {
        "status": "completed",
        "technologies": [
            {"name": name}
            for name in technology_names
        ]
    }


def display_patterns(result: dict):

    print(
        "Primary architecture:",
        result["primary_architecture"]
    )

    print(
        "Total patterns:",
        result["total_patterns_detected"]
    )

    for pattern in result["architecture_patterns"]:

        print(
            f"- {pattern['name']} | "
            f"Score: {pattern['match_score']} | "
            f"Evidence: {pattern['evidence_strength']}"
        )


def test_architecture_pattern_detector():

    print("=" * 60)
    print("ARCHITECTURE PATTERN DETECTION TEST")
    print("=" * 60)

    # ======================================
    # Test 1: Data Science Repository
    # ======================================

    print("\nTEST 1: DATA SCIENCE PROJECT")

    data_structure = analyze_repository_structure([
        "eda2.ipynb",
        "stu_analysis.ipynb",
        "winequality-red.csv",
        "student_ai.xlsx"
    ])

    data_technologies = create_technology_profile([
        "Python",
        "Pandas",
        "NumPy",
        "Matplotlib",
        "Seaborn"
    ])

    data_result = detect_architecture_patterns(
        data_structure,
        data_technologies
    )

    display_patterns(data_result)

    data_patterns = {
        pattern["name"]
        for pattern in data_result[
            "architecture_patterns"
        ]
    }

    assert "Data Science Project" in data_patterns

    assert "Notebook-Based Project" in data_patterns

    assert data_result[
        "primary_architecture"
    ] == "Data Science Project"

    assert "RAG Application" not in data_patterns

    print("[PASS] Data science architecture detection")

    # ======================================
    # Test 2: RAG Backend Application
    # ======================================

    print("\nTEST 2: RAG BACKEND APPLICATION")

    rag_structure = analyze_repository_structure([
        "backend/main.py",
        "backend/api/repository_routes.py",
        "backend/services/rag_services.py",
        "backend/database/models.py",
        "backend/schemas/developer_profile.py",
        "backend/retrieval/hybrid_search.py",
        "backend/retrieval/vector_store.py",
        "backend/generation/groq_client.py",
        "requirements.txt"
    ])

    rag_technologies = create_technology_profile([
        "Python",
        "FastAPI",
        "Groq",
        "ChromaDB",
        "Sentence Transformers",
        "SQLAlchemy"
    ])

    rag_result = detect_architecture_patterns(
        rag_structure,
        rag_technologies
    )

    display_patterns(rag_result)

    rag_patterns = {
        pattern["name"]
        for pattern in rag_result[
            "architecture_patterns"
        ]
    }

    assert "RAG Application" in rag_patterns

    assert "Layered Architecture" in rag_patterns

    assert "REST API Backend" in rag_patterns

    assert "Microservices-style" not in rag_patterns

    assert "Full-Stack Application" not in rag_patterns

    print("[PASS] RAG architecture detection")

    print("[PASS] Layered architecture detection")

    print("[PASS] REST API architecture detection")

    # ======================================
    # Test 3: Full-Stack Application
    # ======================================

    print("\nTEST 3: FULL-STACK APPLICATION")

    full_stack_structure = (
        analyze_repository_structure([
            "frontend/src/App.jsx",
            "frontend/src/components/Navbar.jsx",
            "frontend/package.json",
            "backend/main.py",
            "backend/api/routes.py",
            "backend/services/user_service.py"
        ])
    )

    full_stack_technologies = (
        create_technology_profile([
            "React",
            "JavaScript",
            "Python",
            "FastAPI"
        ])
    )

    full_stack_result = detect_architecture_patterns(
        full_stack_structure,
        full_stack_technologies
    )

    display_patterns(full_stack_result)

    full_stack_patterns = {
        pattern["name"]
        for pattern in full_stack_result[
            "architecture_patterns"
        ]
    }

    assert "Full-Stack Application" in (
        full_stack_patterns
    )

    assert "Frontend Application" in (
        full_stack_patterns
    )

    print("[PASS] Full-stack architecture detection")

    print("[PASS] Frontend architecture detection")

    # ======================================
    # Test 4: Insufficient Evidence
    # ======================================

    print("\nTEST 4: INSUFFICIENT EVIDENCE")

    empty_structure = analyze_repository_structure([
        "README.md"
    ])

    empty_technologies = create_technology_profile([])

    empty_result = detect_architecture_patterns(
        empty_structure,
        empty_technologies
    )

    display_patterns(empty_result)

    assert empty_result[
        "primary_architecture"
    ] is None

    assert empty_result[
        "total_patterns_detected"
    ] == 0

    assert empty_result["warnings"]

    print("[PASS] Insufficient evidence handling")

    print("\n" + "=" * 60)

    print("ALL ARCHITECTURE PATTERN TESTS PASSED")

    print("=" * 60)


if __name__ == "__main__":

    test_architecture_pattern_detector()
