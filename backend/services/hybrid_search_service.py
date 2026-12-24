
from backend.services.search_service import search_repository
from backend.services.keyword_search_service import search_repository_keywords


def reciprocal_rank_fusion(
    semantic_results: list,
    keyword_results: list,
    top_k: int = 5,
    rrf_constant: int = 60
) -> list:
    """
    Combine semantic and BM25 results using Reciprocal Rank Fusion.
    """

    fused_results = {}

    # Process semantic search rankings
    for rank, result in enumerate(semantic_results, start=1):

        chunk_id = result.get("chunk_id")

        if not chunk_id:
            continue

        if chunk_id not in fused_results:
            fused_results[chunk_id] = {
                "chunk": result.copy(),
                "rrf_score": 0.0,
                "semantic_rank": None,
                "keyword_rank": None,
                "matched_by": []
            }

        fused_results[chunk_id]["rrf_score"] += (
            1 / (rrf_constant + rank)
        )

        fused_results[chunk_id]["semantic_rank"] = rank
        fused_results[chunk_id]["matched_by"].append("semantic")

    # Process BM25 keyword search rankings
    for rank, result in enumerate(keyword_results, start=1):

        chunk_id = result.get("chunk_id")

        if not chunk_id:
            continue

        if chunk_id not in fused_results:
            fused_results[chunk_id] = {
                "chunk": result.copy(),
                "rrf_score": 0.0,
                "semantic_rank": None,
                "keyword_rank": None,
                "matched_by": []
            }

        fused_results[chunk_id]["rrf_score"] += (
            1 / (rrf_constant + rank)
        )

        fused_results[chunk_id]["keyword_rank"] = rank
        fused_results[chunk_id]["matched_by"].append("keyword")

    # Sort by combined RRF score
    ranked_results = sorted(
        fused_results.values(),
        key=lambda item: item["rrf_score"],
        reverse=True
    )

    final_results = []

    for item in ranked_results[:top_k]:

        result = item["chunk"].copy()

        result["rrf_score"] = item["rrf_score"]
        result["semantic_rank"] = item["semantic_rank"]
        result["keyword_rank"] = item["keyword_rank"]
        result["matched_by"] = item["matched_by"]

        final_results.append(result)

    return final_results


def hybrid_search_repository(
    repository_id: str,
    query: str,
    top_k: int = 5
) -> dict:
    """
    Perform semantic and keyword searches,
    then combine their results using RRF.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if not 1 <= top_k <= 20:
        raise ValueError("top_k must be between 1 and 20.")

    # 1. Perform semantic search
    semantic_response = search_repository(
        repository_id=repository_id,
        query=query,
        top_k=top_k
    )

    semantic_results = semantic_response.get("results", [])

    # 2. Perform BM25 keyword search
    keyword_response = search_repository_keywords(
        repository_id=repository_id,
        query=query,
        top_k=top_k
    )

    keyword_results = keyword_response.get("results", [])

    # 3. Combine results using RRF
    hybrid_results = reciprocal_rank_fusion(
        semantic_results=semantic_results,
        keyword_results=keyword_results,
        top_k=top_k
    )

    # 4. Return final response
    return {
        "repository_id": repository_id,
        "query": query,
        "search_type": "Hybrid Search (Semantic + BM25 + RRF)",
        "semantic_results_count": len(semantic_results),
        "keyword_results_count": len(keyword_results),
        "total_results": len(hybrid_results),
        "results": hybrid_results
    }
