
import json
from uuid import uuid4

from sqlalchemy import delete

from backend.database.connection import SessionLocal

from backend.database.models import (
    DevelopmentDecision
)

from backend.services.decision_tracker_service import (
    create_decision
)

from backend.services.memory_retrieval_service import (
    retrieve_relevant_decisions
)


REPOSITORY_ID = (
    "repo_49e00ae59f8e4aa4bdad330ea64068d4"
)


TEST_REFERENCE = (
    f"temporary-retrieval-test-{uuid4().hex}"
)


created_ids = []


def create_sample(
    title,
    description,
    rationale,
    status,
    source_type="manual"
):

    result = create_decision(
        repository_id=REPOSITORY_ID,
        title=title,
        description=description,
        rationale=rationale,
        source_type=source_type,
        source_reference=TEST_REFERENCE,
        status=status
    )

    decision_id = result["decision"]["decision_id"]

    created_ids.append(decision_id)

    return decision_id


def print_result(title, result):

    print(f"\n===== {title} =====\n")

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        )
    )


try:

    # Create temporary synthetic decisions

    pandas_id = create_sample(

        title="Use Pandas for data analysis",

        description=(
            "Use Pandas for dataset processing."
        ),

        rationale=(
            "Pandas provides convenient data "
            "cleaning and transformation functions."
        ),

        status="accepted"
    )


    numpy_id = create_sample(

        title="Use NumPy for numerical operations",

        description=(
            "Perform numerical operations using NumPy."
        ),

        rationale=(
            "NumPy provides efficient array operations."
        ),

        status="accepted"
    )


    excel_id = create_sample(

        title="Use Excel for data preprocessing",

        description=(
            "An alternative preprocessing approach."
        ),

        rationale=(
            "Excel provides spreadsheet-based processing."
        ),

        status="rejected"
    )


    inferred_id = create_sample(

        title="Use Matplotlib for visualization",

        description=(
            "Possible visualization approach."
        ),

        rationale=(
            "Matplotlib may provide flexible charts."
        ),

        status="proposed",

        source_type="ai_inferred"
    )


    # Test 1: Pandas retrieval

    result = retrieve_relevant_decisions(
        repository_id=REPOSITORY_ID,
        query="Why did developers choose Pandas?"
    )

    print_result("PANDAS RETRIEVAL", result)

    assert any(
        item["decision_id"] == pandas_id
        for item in result["results"]
    )


    # Test 2: NumPy retrieval

    result = retrieve_relevant_decisions(
        repository_id=REPOSITORY_ID,
        query="Why was NumPy selected?"
    )

    print_result("NUMPY RETRIEVAL", result)

    assert any(
        item["decision_id"] == numpy_id
        for item in result["results"]
    )


    # Test 3: Rejected decision filtering

    result = retrieve_relevant_decisions(
        repository_id=REPOSITORY_ID,
        query="Excel"
    )

    print_result("DEFAULT STATUS FILTER", result)

    assert not any(
        item["decision_id"] == excel_id
        for item in result["results"]
    )


    # Test 4: Historical decision retrieval

    result = retrieve_relevant_decisions(
        repository_id=REPOSITORY_ID,
        query="Excel",
        include_historical=True
    )

    print_result("HISTORICAL DECISIONS", result)

    assert any(
        item["decision_id"] == excel_id
        for item in result["results"]
    )


    # Test 5: AI-inferred decision classification

    result = retrieve_relevant_decisions(
        repository_id=REPOSITORY_ID,
        query="Matplotlib"
    )

    print_result("AI-INFERRED DECISION", result)

    inferred_results = [

        item
        for item in result["results"]
        if item["decision_id"] == inferred_id
    ]

    assert len(inferred_results) == 1

    assert (
        inferred_results[0]["evidence_type"]
        == "ai_inference"
    )

    assert (
        inferred_results[0]["status"]
        == "proposed"
    )


    # Test 6: Unrelated query

    result = retrieve_relevant_decisions(
        repository_id=REPOSITORY_ID,
        query="Kubernetes Redis deployment"
    )

    print_result("UNRELATED QUERY", result)

    assert not any(
        item["decision_id"] in created_ids
        for item in result["results"]
    )


    print(
        "\nAll decision retrieval tests passed."
    )


finally:

    # Remove only the temporary decisions
    # created by this test execution.

    if created_ids:

        with SessionLocal.begin() as db:

            result = db.execute(

                delete(DevelopmentDecision).where(

                    DevelopmentDecision.repository_id
                    == REPOSITORY_ID,

                    DevelopmentDecision.id.in_(
                        created_ids
                    ),

                    DevelopmentDecision.source_reference
                    == TEST_REFERENCE
                )
            )

            deleted_count = result.rowcount

        print(
            f"\nTemporary test decisions removed: "
            f"{deleted_count}"
        )
