
import chromadb

from backend.config import STORAGE_DIR


CHROMA_DIR = STORAGE_DIR / "chroma_db"

CHROMA_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# Create a persistent ChromaDB client
client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)


def get_collection(repository_id: str):
    """
    Get or create a separate collection for each repository.
    """

    collection_name = repository_id.lower()

    collection = client.get_or_create_collection(
        name=collection_name,
        metadata={
            "hnsw:space": "cosine"
        }
    )

    return collection


def store_embeddings(
    repository_id: str,
    chunks: list[dict],
    embeddings: list[list[float]]
):
    """
    Store code embeddings and metadata in ChromaDB.
    """

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Number of chunks and embeddings must match."
        )

    collection = get_collection(repository_id)

    # Remove old entries before re-indexing this repository
    existing = collection.get(
        include=["metadatas"]
    )

    existing_ids = existing.get("ids", [])

    if existing_ids:
        collection.delete(ids=existing_ids)

    batch_size = 100

    for start in range(0, len(chunks), batch_size):

        batch_chunks = chunks[start:start + batch_size]
        batch_embeddings = embeddings[start:start + batch_size]

        ids = [
            chunk["chunk_id"]
            for chunk in batch_chunks
        ]

        documents = [
            chunk["content"]
            for chunk in batch_chunks
        ]

        metadatas = []

        for chunk in batch_chunks:
            metadatas.append({
                "repository_id": repository_id,
                "file_path": str(chunk["file_path"]),
                "symbol_name": str(chunk["symbol_name"]),
                "symbol_type": str(chunk["symbol_type"]),
                "language": str(chunk["language"]),
                "start_line": int(chunk["start_line"]),
                "end_line": int(chunk["end_line"]),
                "part_number": int(chunk["part_number"])
            })

        collection.add(
            ids=ids,
            embeddings=batch_embeddings,
            documents=documents,
            metadatas=metadatas
        )

    return {
        "collection_name": collection.name,
        "stored_chunks": len(chunks)
    }


def search_similar_code(
    repository_id: str,
    query_embedding: list[float],
    top_k: int = 5
):
    """
    Search for similar code chunks in ChromaDB.
    """

    collection = get_collection(repository_id)

    if collection.count() == 0:
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    search_results = []

    for i in range(len(results["ids"][0])):

        search_results.append({
            "chunk_id": results["ids"][0][i],
            "content": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i]
        })

    return search_results
