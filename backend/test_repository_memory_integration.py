
from backend.services.repository_memory_service import (
    get_repository_history
)

from backend.services.decision_tracker_service import (
    get_repository_decisions
)

from backend.services.history_analytics_service import (
    analyze_repository_history
)

from backend.services.memory_context_service import (
    build_memory_context
)

from backend.services.rag_services import (
    generate_rag_answer
)


REPOSITORY_ID = "repo_49e00ae59f8e4aa4bdad330ea64068d4"


def run_integration_tests():

    print("=" * 60)
    print("REPOSITORY MEMORY FINAL INTEGRATION")
    print("=" * 60)

    # Test 1: Git history retrieval

    history = get_repository_history(
        repository_id=REPOSITORY_ID,
        limit=100
    )

    assert history["returned_commits"] == 2

    print("[PASS] Git history retrieval")


    # Test 2: Development decision retrieval

    decisions = get_repository_decisions(
        repository_id=REPOSITORY_ID,
        limit=100
    )

    assert isinstance(decisions["decisions"], list)

    print("[PASS] Development decision retrieval")


    # Test 3: Repository analytics

    analytics = analyze_repository_history(
        repository_id=REPOSITORY_ID,
        limit=100
    )

    assert analytics["total_analyzed_commits"] == 2
    assert analytics["total_contributors"] == 1
    assert analytics["total_unique_changed_files"] == 4

    print("[PASS] Repository history analytics")


    # Test 4: Memory context generation

    memory = build_memory_context(
        repository_id=REPOSITORY_ID,
        query="Who added eda2.ipynb?"
    )

    assert memory["git_memory_available"] is True
    assert memory["included_commits"] > 0
    assert memory["memory_context"].strip()

    print("[PASS] Repository memory context generation")


    # Test 5: Memory-enhanced RAG

    result = generate_rag_answer(
        repository_id=REPOSITORY_ID,
        query=(
            "Who added eda2.ipynb and where "
            "are missing values checked in this notebook?"
        ),
        top_k=5
    )

    assert result["answer"].strip()
    assert result["git_sources_count"] > 0
    assert result["code_sources_count"] > 0
    assert result["retrieval_mode"] == "code_and_memory"

    print("[PASS] Memory-enhanced RAG integration")


    # Display generated response

    print("\n" + "=" * 60)
    print("FINAL RAG RESPONSE")
    print("=" * 60)

    print(result["answer"])

    print("\nRetrieval mode:", result["retrieval_mode"])
    print("Code sources:", result["code_sources_count"])
    print("Git sources:", result["git_sources_count"])
    print("Decision sources:", result["decision_sources_count"])
    print("Snapshot verified:", result["snapshot_verified"])

    print("\n" + "=" * 60)
    print("ALL 5 INTEGRATION TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":

    run_integration_tests()
