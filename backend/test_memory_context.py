
import json

from backend.services.memory_context_service import (
    build_memory_context,
    format_decision_context,
    MAX_MEMORY_CONTEXT_CHARS
)


REPOSITORY_ID = (
    "repo_49e00ae59f8e4aa4bdad330ea64068d4"
)


TEST_QUERIES = [

    "Who added eda2.ipynb?",

    "When was student_ai.xlsx added?",

    "Show latest commits",

    "Explain Redis caching"
]


results = []


for query in TEST_QUERIES:

    print("\n" + "=" * 60)

    print(f"QUERY: {query}")

    result = build_memory_context(

        repository_id=REPOSITORY_ID,

        query=query
    )

    results.append(result)

    print(

        json.dumps(

            result,

            indent=4,

            ensure_ascii=False
        )
    )

    assert (
        result["context_length"]
        <= MAX_MEMORY_CONTEXT_CHARS
    )

    assert len(result["sources"]) == (

        result["included_commits"]

        + result["included_decisions"]
    )


# Test 1: File-based memory context

assert results[0]["included_commits"] >= 1

assert (
    "eda2.ipynb"
    in results[0]["memory_context"]
)

assert (
    "Abhi_vadapalli0604"
    in results[0]["memory_context"]
)


# Test 2: Historical file context

assert results[1]["included_commits"] >= 1

assert (
    "student_ai.xlsx"
    in results[1]["memory_context"]
)


# Test 3: Recent commit context

assert results[2]["included_commits"] == 2


# Test 4: Unrelated commit query

assert results[3]["included_commits"] == 0


# Test 5: Snapshot warning

assert results[0]["snapshot_verified"] is False

assert (
    "Snapshot warning"
    in results[0]["memory_context"]
)


# Test 6: Synthetic AI-inferred decision
# Test formatting without inserting fake
# decisions into PostgreSQL.

sample_decision = {

    "decision_id": 999,

    "title": "Synthetic visualization decision",

    "description": "Temporary formatting test",

    "rationale": "Possible charting approach",

    "source_type": "ai_inferred",

    "source_reference": None,

    "evidence_type": "ai_inference",

    "status": "proposed",

    "created_at": "2026-01-01T00:00:00+00:00"
}


formatted_decision = format_decision_context(
    sample_decision
)


assert (
    "Evidence warning"
    in formatted_decision
)

assert (
    "Status warning"
    in formatted_decision
)


# Test 7: Missing repository memory

missing_result = build_memory_context(

    repository_id=(
        "repo_00000000000000000000000000000000"
    ),

    query="Show latest commits"
)


assert (
    missing_result["git_memory_available"]
    is False
)

assert (
    missing_result["decision_memory_available"]
    is False
)

assert missing_result["included_commits"] == 0

assert missing_result["included_decisions"] == 0


print("\nAll memory context tests passed.")
