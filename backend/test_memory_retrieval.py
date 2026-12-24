
import json

from backend.services.memory_retrieval_service import (
    retrieve_relevant_commits
)


REPOSITORY_ID = (
    "repo_49e00ae59f8e4aa4bdad330ea64068d4"
)


TEST_QUERIES = [

    "Who added eda2.ipynb?",

    "When was student_ai.xlsx added?",

    "What changed in commit f72702c?",

    "Show latest commits",

    "Who is Abhi_vadapalli0604?",

    "Explain Redis caching"
]


results = []

for query in TEST_QUERIES:

    print("\n" + "=" * 60)

    print(f"QUERY: {query}")

    result = retrieve_relevant_commits(
        repository_id=REPOSITORY_ID,
        query=query,
        top_k=3
    )

    results.append(result)

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        )
    )


# Validate file-based retrieval
assert results[0]["total_results"] >= 1

assert (
    results[0]["results"][0]["short_hash"]
    == "f72702c"
)


# Validate initial commit retrieval
assert results[1]["total_results"] >= 1

assert (
    results[1]["results"][0]["short_hash"]
    == "8b4b0e3"
)


# Validate commit hash retrieval
assert results[2]["total_results"] >= 1

assert (
    results[2]["results"][0]["short_hash"]
    == "f72702c"
)


# Validate recent commits retrieval
assert results[3]["total_results"] == 2

assert (
    results[3]["retrieval_mode"]
    == "recent_commits"
)


# Validate author-based retrieval
assert results[4]["total_results"] == 2


# Validate unrelated query
assert results[5]["total_results"] == 0


print("\nAll memory retrieval tests passed.")
