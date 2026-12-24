
from backend.services.history_analytics_service import (
    analyze_repository_history
)

from backend.services.decision_tracker_service import (
    get_repository_decisions
)

from backend.generation.history_report_prompt import (
    build_history_report_prompt
)

from backend.services.llm_service import (
    generate_llm_response
)


MAX_REPORT_TOKENS = 4096


def generate_repository_history_report(
    repository_id: str,
    limit: int = 100
) -> dict:
    """
    Generate an AI-powered repository
    development history report.
    """

    # Step 1: Validate input

    if not repository_id or not repository_id.strip():
        raise ValueError(
            "Repository ID cannot be empty."
        )

    if not 1 <= limit <= 1000:
        raise ValueError(
            "Limit must be between 1 and 1000."
        )

    # Step 2: Analyze repository history

    analytics = analyze_repository_history(
        repository_id=repository_id,
        limit=limit
    )

    # Step 3: Retrieve development decisions

    decision_response = get_repository_decisions(
        repository_id=repository_id,
        limit=100
    )

    decisions = decision_response.get(
        "decisions", []
    )

    # Step 4: Exclude test records

    decisions = [

        decision for decision in decisions

        if not (
            decision.get("title") or ""
        ).startswith("[TEST]")

        and (
            decision.get("source_reference") or ""
        ) != "Decision tracker test fixture"

        and not (
            decision.get("source_reference") or ""
        ).startswith("temporary-retrieval-test-")
    ]

    # Step 5: Prepare warnings

    warnings = []

    if not analytics.get("snapshot_verified"):
        warnings.append(
            "Git history has not been verified "
            "against the exact imported source revision."
        )

    if not decisions:
        warnings.append(
            "No documented development decisions "
            "were retrieved."
        )

    warnings.append(
        "Statistics represent analyzed stored "
        "commits, not necessarily complete history."
    )

    # Step 6: Prepare evidence references

    commit_sources = [

        {
            "source_type": "git_commit",
            "commit_hash": commit["commit_hash"],
            "author": commit["author"],
            "date": commit["date"],
            "message": commit["message"]
        }

        for commit in analytics.get(
            "timeline", []
        )[:20]
    ]

    decision_sources = [

        {
            "source_type": "development_decision",
            "decision_id": decision["decision_id"],
            "title": decision["title"],
            "status": decision["status"],
            "decision_source_type": decision[
                "source_type"
            ]
        }

        for decision in decisions[:10]
    ]

    # Step 7: Prepare response

    response = {

        "repository_id": repository_id,

        "repository_name": analytics[
            "repository_name"
        ],

        "report_type": "AI Repository History Report",

        "snapshot_verified": analytics[
            "snapshot_verified"
        ],

        "total_analyzed_commits": analytics[
            "total_analyzed_commits"
        ],

        "total_contributors": analytics[
            "total_contributors"
        ],

        "total_unique_changed_files": analytics[
            "total_unique_changed_files"
        ],

        "total_decisions_retrieved": len(decisions),

        "commit_sources_count": len(commit_sources),

        "decision_sources_count": len(decision_sources),

        "analytics": analytics,

        "sources": commit_sources + decision_sources,

        "warnings": warnings
    }

    # Step 8: Handle missing evidence

    if (
        analytics["total_analyzed_commits"] == 0
        and not decisions
    ):

        response["status"] = "no_evidence"

        response["report"] = (
            "Insufficient repository history and "
            "development decisions to generate "
            "a meaningful report."
        )

        return response

    # Step 9: Build history report prompt

    prompt = build_history_report_prompt(
        analytics=analytics,
        decisions=decisions
    )

    # Step 10: Generate report using Groq

    report = generate_llm_response(
        prompt=prompt,
        max_tokens=MAX_REPORT_TOKENS
    )

    if not report or not report.strip():
        raise RuntimeError(
            "The LLM returned an empty history report."
        )

    # Step 11: Return final report

    response["status"] = "success"

    response["report"] = report

    return response
