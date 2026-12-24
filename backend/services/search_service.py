
from backend.retrieval.embeddings import generate_query_embedding
from backend.retrieval.vector_store import search_similar_code


def search_repository(
    repository_id: str,
    query: str,
    top_k: int = 5
) -> dict:
    """
    Find code chunks relevant to a natural-language question.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if not 1 <= top_k <= 20:
        raise ValueError("top_k must be between 1 and 20.")

    # Convert the user's question into an embedding
    query_embedding = generate_query_embedding(query.strip())

    # Search the repository's ChromaDB collection
    results = search_similar_code(
        repository_id=repository_id,
        query_embedding=query_embedding,
        top_k=top_k
    )

    return {
        "repository_id": repository_id,
        "query": query,
        "total_results": len(results),
        "results": results
    }
