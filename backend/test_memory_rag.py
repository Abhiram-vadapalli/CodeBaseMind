
import json

from backend.services.rag_services import (
    generate_rag_answer
)


REPOSITORY_ID = (
    "repo_49e00ae59f8e4aa4bdad330ea64068d4"
)


TEST_QUERIES = [
    "Where are missing values checked?",
    "Who added eda2.ipynb?",
    "When was student_ai.xlsx added?",
    "What changed in commit f72702c?",
    "Show latest commits",
    "Why did the developers choose Pandas?"
]


for query in TEST_QUERIES:

    print("\n" + "=" * 70)

    print(f"QUESTION: {query}")

    result = generate_rag_answer(
        repository_id=REPOSITORY_ID,
        query=query,
        top_k=5
    )

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        )
    )

    assert result["answer"].strip()

    assert result["retrieval_mode"] in {
        "code_only",
        "memory_only",
        "code_and_memory",
        "no_evidence"
    }

    assert len(result["sources"]) == (
        result["code_sources_count"]
    )

    assert len(result["memory_sources"]) == (
        result["git_sources_count"]
        + result["decision_sources_count"]
    )


print("\nAll basic RAG integration tests passed.")
