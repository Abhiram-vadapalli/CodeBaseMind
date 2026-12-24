
import re

from backend.services.repository_memory_service import (
    get_repository_history
)

from backend.services.decision_tracker_service import (
    get_repository_decisions
)


STOP_WORDS = {
    "a", "an", "the", "is", "was", "were",
    "are", "in", "on", "at", "to", "for",
    "of", "and", "or", "by", "with", "it",
    "this", "that", "what", "which", "who",
    "when", "where", "why", "how", "did",
    "does", "do", "has", "have", "been",
    "be", "me", "show", "tell", "about",
    "repository", "commit", "commits",
    "file", "files", "please"
}


RECENCY_TERMS = {
    "latest",
    "recent",
    "newest",
    "last"
}


def extract_query_keywords(query: str) -> list[str]:
    """
    Extract meaningful keywords from a user question.
    """

    tokens = re.findall(
        r"[a-zA-Z0-9_./-]+",
        query.lower()
    )

    keywords = []

    for token in tokens:

        token = token.strip("./-")

        if (
            len(token) > 1
            and token not in STOP_WORDS
            and token not in keywords
        ):
            keywords.append(token)

    return keywords


def calculate_commit_relevance(
    commit: dict,
    keywords: list[str]
) -> dict:
    """
    Calculate a relevance score for a Git commit.
    """

    score = 0
    matched_fields = set()

    commit_hash = commit["commit_hash"].lower()
    short_hash = commit["short_hash"].lower()
    message = commit["message"].lower()
    author = commit["author_name"].lower()

    file_paths = []

    for change in commit.get("file_changes", []):

        for field in (
            "file_path",
            "old_path",
            "new_path"
        ):

            value = change.get(field)

            if value:
                file_paths.append(value.lower())

    for keyword in keywords:

        # Commit hash matching
        if (
            keyword == short_hash
            or keyword == commit_hash
            or (
                len(keyword) >= 7
                and commit_hash.startswith(keyword)
            )
        ):

            score += 10
            matched_fields.add("commit_hash")

        # File path matching
        if any(
            keyword in path
            for path in file_paths
        ):

            score += 5
            matched_fields.add("file_path")

        # Commit message matching
        if keyword in message:

            score += 3
            matched_fields.add("commit_message")

        # Author matching
        if keyword in author:

            score += 2
            matched_fields.add("author_name")

    return {
        "relevance_score": score,
        "matched_fields": sorted(matched_fields)
    }


def retrieve_relevant_commits(
    repository_id: str,
    query: str,
    top_k: int = 5
) -> dict:
    """
    Retrieve relevant Git commits from
    PostgreSQL repository memory.
    """

    query = query.strip()

    if not query:
        raise ValueError("Query cannot be empty.")

    if len(query) > 2000:
        raise ValueError("Query is too long.")

    if not 1 <= top_k <= 20:
        raise ValueError(
            "top_k must be between 1 and 20."
        )

    keywords = extract_query_keywords(query)

    try:

        history = get_repository_history(
            repository_id=repository_id,
            limit=100
        )

    except FileNotFoundError:

        return {
            "repository_id": repository_id,
            "query": query,
            "keywords": keywords,
            "memory_available": False,
            "snapshot_verified": False,
            "total_results": 0,
            "results": []
        }

    commits = history["commits"]

    ranked_commits = []

    # Identify recent-history requests
    recency_requested = any(
        keyword in RECENCY_TERMS
        for keyword in keywords
    )

    search_keywords = [
        keyword
        for keyword in keywords
        if keyword not in RECENCY_TERMS
    ]

    for commit in commits:

        relevance = calculate_commit_relevance(
            commit=commit,
            keywords=search_keywords
        )

        if relevance["relevance_score"] > 0:

            ranked_commits.append({
                **commit,
                **relevance
            })

    # Sort by relevance and then commit date
    ranked_commits.sort(
        key=lambda item: (
            item["relevance_score"],
            item["commit_date"]
        ),
        reverse=True
    )

    retrieval_mode = "keyword_matching"

    # Return recent commits for general recency queries
    if (
        not ranked_commits
        and recency_requested
        and not search_keywords
    ):

        retrieval_mode = "recent_commits"

        ranked_commits = [
            {
                **commit,
                "relevance_score": 0,
                "matched_fields": ["recency"]
            }
            for commit in commits[:top_k]
        ]

    results = ranked_commits[:top_k]

    return {
        "repository_id": repository_id,
        "query": query,
        "keywords": keywords,
        "memory_available": True,
        "snapshot_verified": history[
            "snapshot_verified"
        ],
        "retrieval_mode": retrieval_mode,
        "total_commits_searched": len(commits),
        "total_results": len(results),
        "results": results
    }


DECISION_STOP_WORDS = {
    "use", "used", "using",
    "choose", "chosen", "selected",
    "select", "decision", "decisions",
    "developer", "developers",
    "reason", "reasons", "made",
    "project", "explain"
}


def calculate_decision_relevance(
    decision: dict,
    keywords: list[str]
) -> dict:
    """
    Calculate relevance based on decision title,
    description and documented rationale.
    """

    score = 0
    matched_fields = set()

    title = (decision.get("title") or "").lower()

    description = (
        decision.get("description") or ""
    ).lower()

    rationale = (
        decision.get("rationale") or ""
    ).lower()

    for keyword in keywords:

        if keyword in title:

            score += 5
            matched_fields.add("title")

        if keyword in description:

            score += 3
            matched_fields.add("description")

        if keyword in rationale:

            score += 4
            matched_fields.add("rationale")

    # Prefer accepted decisions when relevant
    if score > 0:

        if decision.get("status") == "accepted":

            score += 2

    return {
        "relevance_score": score,
        "matched_fields": sorted(matched_fields)
    }


def retrieve_relevant_decisions(
    repository_id: str,
    query: str,
    top_k: int = 5,
    include_historical: bool = False
) -> dict:
    """
    Retrieve relevant development decisions
    from PostgreSQL repository memory.
    """

    query = query.strip()

    if not query:
        raise ValueError("Query cannot be empty.")

    if len(query) > 2000:
        raise ValueError("Query is too long.")

    if not 1 <= top_k <= 20:
        raise ValueError(
            "top_k must be between 1 and 20."
        )

    keywords = [
        keyword
        for keyword in extract_query_keywords(query)
        if keyword not in DECISION_STOP_WORDS
    ]

    try:

        decision_data = get_repository_decisions(
            repository_id=repository_id,
            limit=500
        )

    except FileNotFoundError:

        return {
            "repository_id": repository_id,
            "query": query,
            "keywords": keywords,
            "memory_available": False,
            "total_results": 0,
            "results": []
        }

    decisions = decision_data["decisions"]

    ranked_decisions = []
    total_searched = 0

    for decision in decisions:

        # Prevent test fixtures from entering RAG
        if (
            decision["title"].startswith("[TEST]")
            or decision.get("source_reference")
            == "Decision tracker test fixture"
        ):
            continue

        # Exclude inactive decisions by default
        if not include_historical:

            if decision["status"] not in {
                "accepted",
                "proposed"
            }:
                continue

        total_searched += 1

        relevance = calculate_decision_relevance(
            decision=decision,
            keywords=keywords
        )

        if relevance["relevance_score"] <= 0:
            continue

        # Classify evidence without claiming verification
        if decision["source_type"] == "ai_inferred":

            evidence_type = "ai_inference"

        elif decision["source_type"] == "manual":

            evidence_type = "developer_recorded"

        else:

            evidence_type = "source_referenced"

        ranked_decisions.append({

            **decision,

            **relevance,

            "evidence_type": evidence_type
        })

    ranked_decisions.sort(
        key=lambda item: (
            item["relevance_score"],
            item["created_at"]
        ),
        reverse=True
    )

    results = ranked_decisions[:top_k]

    return {
        "repository_id": repository_id,
        "query": query,
        "keywords": keywords,
        "memory_available": True,
        "include_historical": include_historical,
        "total_decisions_searched": total_searched,
        "total_results": len(results),
        "results": results
    }
