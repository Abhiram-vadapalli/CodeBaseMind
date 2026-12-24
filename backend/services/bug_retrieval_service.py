from backend.analysis.error_parser import (
    parse_error
)

from backend.services.hybrid_search_service import (
    hybrid_search_repository
)


def build_bug_search_query(parsed_error: dict) -> str:

    query_parts = [
        parsed_error.get("error_type"),
        parsed_error.get("error_message"),
        parsed_error.get("file_path"),
        parsed_error.get("function_name")
    ]

    query_parts.extend(
        parsed_error.get("keywords", [])
    )

    query_parts = [
        str(part).strip()
        for part in query_parts
        if part and part != "Unknown"
    ]

    # Remove duplicate query parts
    query_parts = list(dict.fromkeys(query_parts))

    return " ".join(query_parts)


def retrieve_bug_context(
    repository_id: str,
    error_text: str
) -> dict:

    # Step 1: Parse the error
    parsed_error = parse_error(error_text)

    # Step 2: Build the search query
    search_query = build_bug_search_query(
        parsed_error
    )

    # Step 3: Retrieve relevant repository code
    search_result = hybrid_search_repository(
        repository_id,
        search_query
    )

    # Step 4: Extract relevant code chunks
    relevant_code = []

    for result in search_result.get("results", []):

        metadata = result.get("metadata") or {}

        relevant_code.append({
            "chunk_id": result.get("chunk_id"),

            "file_path": result.get("file_path")
                or metadata.get("file_path")
                or "Unknown",

            "content": result.get("content", ""),

            "start_line": result.get("start_line")
                or metadata.get("start_line"),

            "end_line": result.get("end_line")
                or metadata.get("end_line"),

            "rrf_score": result.get("rrf_score"),

            "matched_by": result.get("matched_by", [])
        })

    return {
        "repository_id": repository_id,
        "analysis_type": "Bug Context Retrieval",
        "parsed_error": parsed_error,
        "search_query": search_query,
        "total_relevant_chunks": len(relevant_code),
        "relevant_code": relevant_code
    }