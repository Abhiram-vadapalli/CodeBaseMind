
import re
import logging

from sqlalchemy.exc import SQLAlchemyError

from backend.services.hybrid_search_service import (
    hybrid_search_repository
)

from backend.services.llm_service import (
    generate_llm_response
)

from backend.services.memory_context_service import (
    build_memory_context
)
from backend.generation.memory_rag_prompt import (
    build_memory_rag_prompt
)

logger = logging.getLogger(__name__)


MAX_CODE_CONTEXT_CHARS = 20000

MAX_QUERY_CHARS = 2000


def build_code_context(results: list) -> dict:
    """
    Convert hybrid search results into bounded
    source code context and source references.
    """

    context_parts = []

    sources = []

    current_length = 0

    for result in results:

        metadata = result.get("metadata") or {}

        file_path = (
            result.get("file_path")
            or metadata.get("file_path")
            or "Unknown file"
        )

        start_line = (
            result.get("start_line")
            or metadata.get("start_line")
        )

        end_line = (
            result.get("end_line")
            or metadata.get("end_line")
        )

        content = result.get("content") or ""

        if not content.strip():
            continue

        source_number = len(sources) + 1

        block = (
            f"SOURCE {source_number}\n"
            f"File: {file_path}\n"
            f"Lines: {start_line} - {end_line}\n\n"
            f"Content:\n{content}"
        )

        separator_length = (
            2 if context_parts else 0
        )

        if (
            current_length
            + len(block)
            + separator_length
            > MAX_CODE_CONTEXT_CHARS
        ):
            continue

        context_parts.append(block)

        current_length += (
            len(block) + separator_length
        )

        sources.append({

            "file_path": file_path,

            "start_line": start_line,

            "end_line": end_line,

            "chunk_id": result.get("chunk_id"),

            "matched_by": result.get(
                "matched_by", []
            ),

            "rrf_score": result.get("rrf_score")
        })

    return {

        "context": "\n\n".join(context_parts),

        "sources": sources,

        "included_chunks": len(sources),

        "context_length": current_length
    }


def generate_rag_answer(
    repository_id: str,
    query: str,
    top_k: int = 5
) -> dict:
    """
    Generate an evidence-based repository answer
    using source code, Git history and documented
    development decisions.
    """

    # Step 1: Validate inputs

    if not query or not query.strip():

        raise ValueError(
            "Question cannot be empty."
        )

    query = query.strip()

    if len(query) > MAX_QUERY_CHARS:

        raise ValueError(
            "Question cannot exceed 2000 characters."
        )

    if not 1 <= top_k <= 20:

        raise ValueError(
            "top_k must be between 1 and 20."
        )

    if not re.fullmatch(
        r"repo_[a-f0-9]{32}",
        repository_id
    ):

        raise ValueError(
            "Invalid repository ID."
        )

    warnings = []

    # Step 2: Retrieve repository memory

    try:

        memory_data = build_memory_context(

            repository_id=repository_id,

            query=query,

            commit_top_k=5,

            decision_top_k=5,

            include_historical=False
        )

    except SQLAlchemyError:

        logger.exception(
            "Repository memory retrieval failed."
        )

        warnings.append(
            "Repository memory is temporarily "
            "unavailable."
        )

        memory_data = {

            "git_memory_available": False,

            "decision_memory_available": False,

            "snapshot_verified": False,

            "included_commits": 0,

            "included_decisions": 0,

            "memory_context": "",

            "sources": []
        }

    # Step 3: Retrieve source code

    try:

        search_response = hybrid_search_repository(

            repository_id=repository_id,

            query=query,

            top_k=top_k
        )

    except FileNotFoundError:

        warnings.append(
            "Repository code index or required "
            "search files were not found."
        )

        search_response = {

            "search_type": None,

            "semantic_results_count": 0,

            "keyword_results_count": 0,

            "results": []
        }

    results = search_response.get(
        "results", []
    )

    # Step 4: Build source code context

    code_data = build_code_context(
        results
    )

    code_context = code_data["context"]

    code_sources = code_data["sources"]

    memory_context = memory_data[
        "memory_context"
    ]

    memory_sources = memory_data["sources"]

    included_commits = memory_data[
        "included_commits"
    ]

    included_decisions = memory_data[
        "included_decisions"
    ]

    # Step 5: Check evidence availability

    has_code = bool(code_sources)

    has_git_history = included_commits > 0

    has_decisions = included_decisions > 0

    if (
        has_git_history
        and not memory_data["snapshot_verified"]
    ):

        warnings.append(
            "Git history has not been verified "
            "against the exact imported source "
            "revision."
        )

    if has_code and (
        has_git_history or has_decisions
    ):

        retrieval_mode = "code_and_memory"

    elif has_code:

        retrieval_mode = "code_only"

    elif has_git_history or has_decisions:

        retrieval_mode = "memory_only"

    else:

        retrieval_mode = "no_evidence"

    # Step 6: Prepare response metadata

    response_data = {

        "repository_id": repository_id,

        "question": query,

        "search_type": search_response.get(
            "search_type"
        ),

        "semantic_results_count": (
            search_response.get(
                "semantic_results_count", 0
            )
        ),

        "keyword_results_count": (
            search_response.get(
                "keyword_results_count", 0
            )
        ),

        "retrieval_mode": retrieval_mode,

        "code_sources_count": len(
            code_sources
        ),

        "git_sources_count": included_commits,

        "decision_sources_count": (
            included_decisions
        ),

        "git_memory_available": memory_data[
            "git_memory_available"
        ],

        "decision_memory_available": memory_data[
            "decision_memory_available"
        ],

        "snapshot_verified": memory_data[
            "snapshot_verified"
        ],

        "sources": code_sources,

        "memory_sources": memory_sources,

        "warnings": warnings
    }

    # Step 7: Avoid unnecessary LLM calls

    if retrieval_mode == "no_evidence":

        response_data["answer"] = (

            "I couldn't find sufficient source "
            "code, Git history or documented "
            "development decisions to answer "
            "your question."
        )

        return response_data

    # Step 8: Prepare available contexts

    if not code_context:

        code_context = (
            "No relevant source code "
            "context is available."
        )

    if not memory_context:

        memory_context = (
            "No repository memory "
            "context is available."
        )


     # Step 9: Build unified RAG prompt

    prompt = build_memory_rag_prompt(
        query=query,
        code_context=code_context,
        memory_context=memory_context,
        warnings=warnings
    )

    # Step 10: Generate answer using Groq

    answer = generate_llm_response(
        prompt=prompt,
        max_tokens=4096
    )

    if not answer.strip():
        raise RuntimeError(
            "The LLM returned an empty response."
        )

    # Step 11: Return final response

    response_data["answer"] = answer

    return response_data
