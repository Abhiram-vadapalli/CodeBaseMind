
import json

from copy import deepcopy

from backend.services.personalized_learning_path_service import (
    generate_personalized_learning_path
)

from backend.services.onboarding_memory_service import (
    generate_onboarding_memory,
    MAX_CONTEXT_CHARACTERS
)

from backend.test_personalized_learning_path_service import (
    create_developer_profile,
    REPOSITORY_ID
)


def test_onboarding_memory_service():

    developer_profile = create_developer_profile()

    # Generate the existing personalized learning path.

    learning_path = generate_personalized_learning_path(

        repository_id=REPOSITORY_ID,

        developer_profile=developer_profile,

        refresh_profiles=False
    )

    assert learning_path["validation"]["is_valid"]

    print("[PASS] Personalized learning path generated")

    original_snapshot = deepcopy(learning_path)

    # Generate historical onboarding context.

    result = generate_onboarding_memory(

        repository_id=REPOSITORY_ID,

        learning_path=learning_path,

        top_k=3
    )

    assert result["validation"]["is_valid"]

    assert result["repository_id"] == REPOSITORY_ID

    print("[PASS] Onboarding memory generation")

    # Verify stored Git history is accessible.

    assert result["git_memory_available"], (
        "Stored Git memory is unavailable. "
        "Check PostgreSQL and repository memory sync."
    )

    assert result["summary"][
        "total_relevant_commits"
    ] > 0

    print("[PASS] Git commit retrieval")

    # Verify duplicate commits are removed.

    commit_ids = [

        item["source_id"]

        for item in result["relevant_commits"]
    ]

    assert len(commit_ids) == len(set(commit_ids))

    print("[PASS] Duplicate memory removal")

    # Verify learning activity associations.

    allocated_ids = set(

        learning_path["budget_allocation"][
            "allocated_activity_ids"
        ]
    )

    for item in result["activity_memory_mapping"]:

        assert item["activity_id"] in allocated_ids

    print("[PASS] Activity memory mapping")

    # Verify bounded historical context.

    assert result["context_length"] <= (
        MAX_CONTEXT_CHARACTERS
    )

    assert result["context_length"] == len(
        result["memory_context"]
    )

    print("[PASS] Memory context size validation")

    # Verify original learning path is unchanged.

    assert learning_path == original_snapshot

    print("[PASS] Original learning path preservation")

    # Verify JSON compatibility.

    json.dumps(result, allow_nan=False)

    print("[PASS] JSON serialization")

    # Display results.

    print("\nONBOARDING MEMORY SUMMARY")

    for key, value in result["summary"].items():

        print(f"{key}: {value}")

    print("\nMEMORY AVAILABILITY")

    print(
        "Git memory:",
        result["git_memory_available"]
    )

    print(
        "Decision memory:",
        result["decision_memory_available"]
    )

    print(
        "Snapshot verified:",
        result["snapshot_verified"]
    )

    print("\nRELEVANT COMMITS")

    for item in result["relevant_commits"]:

        record = item["record"]

        print(

            record["commit_hash"][:7],

            "|",

            record.get("message"),

            "| Matched queries:",

            len(item["matched_query_ids"])
        )

    print("\nACTIVITY MEMORY MAPPING")

    for item in result["activity_memory_mapping"]:

        print(

            item["title"],

            "| Historical sources:",

            item["total_related_sources"]
        )

    print("\nWARNINGS")

    for warning in result["warnings"]:

        print("-", warning)

    print("\nVALIDATION")

    print(
        json.dumps(
            result["validation"],
            indent=2
        )
    )

    return result


if __name__ == "__main__":

    print("=" * 60)

    print("ONBOARDING MEMORY SERVICE TEST")

    print("=" * 60)

    test_onboarding_memory_service()

    print("\n" + "=" * 60)

    print("ALL ONBOARDING MEMORY SERVICE TESTS PASSED")

    print("=" * 60)
