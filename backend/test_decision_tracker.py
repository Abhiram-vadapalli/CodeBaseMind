
import json

from backend.services.decision_tracker_service import (
    create_decision,
    get_decision,
    get_repository_decisions,
    update_decision_status,
    search_decisions
)


REPOSITORY_ID = (
    "repo_49e00ae59f8e4aa4bdad330ea64068d4"
)


def print_result(title, result):

    print(f"\n===== {title} =====\n")

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        )
    )


# Test 1: Create a sample decision

created = create_decision(
    repository_id=REPOSITORY_ID,

    title="[TEST] Use Pandas for data analysis",

    description=(
        "Sample development decision for testing "
        "the repository decision tracker."
    ),

    rationale=(
        "Pandas provides convenient functions for "
        "data cleaning, transformation, missing-value "
        "analysis and exploratory data analysis."
    ),

    source_type="manual",

    source_reference="Decision tracker test fixture",

    status="proposed"
)

print_result("CREATING DECISION", created)


DECISION_ID = created["decision"]["decision_id"]


# Test 2: Retrieve the decision

retrieved = get_decision(
    repository_id=REPOSITORY_ID,
    decision_id=DECISION_ID
)

print_result("RETRIEVING DECISION", retrieved)


# Test 3: Update decision status

updated = update_decision_status(
    repository_id=REPOSITORY_ID,
    decision_id=DECISION_ID,
    new_status="accepted"
)

print_result("UPDATING DECISION STATUS", updated)


# Test 4: Retrieve accepted decisions

decisions = get_repository_decisions(
    repository_id=REPOSITORY_ID,
    status="accepted"
)

print_result("ACCEPTED DECISIONS", decisions)


# Test 5: Search decisions

search_result = search_decisions(
    repository_id=REPOSITORY_ID,
    query="Pandas"
)

print_result("SEARCH RESULTS", search_result)


# Test 6: Verify results

assert retrieved["decision_id"] == DECISION_ID

assert updated["new_status"] == "accepted"

assert any(
    item["decision_id"] == DECISION_ID
    for item in decisions["decisions"]
)

assert any(
    item["decision_id"] == DECISION_ID
    for item in search_result["decisions"]
)

print("\nAll decision tracker tests passed.")
