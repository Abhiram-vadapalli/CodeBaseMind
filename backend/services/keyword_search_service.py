from backend.retrieval.keyword_search import keyword_search


def search_repository_keywords(
    repository_id: str,
    query: str,
    top_k: int = 5
) -> dict:

    results = keyword_search(
        repository_id,
        query,
        top_k
    )

    return {
        "repository_id": repository_id,
        "query": query,
        "search_type": "BM25 keyword search",
        "total_results": len(results),
        "results": results
    }