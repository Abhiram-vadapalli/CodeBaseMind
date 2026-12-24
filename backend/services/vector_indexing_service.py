
import json

from pathlib import Path

from backend.config import STORAGE_DIR

from backend.retrieval.embeddings import generate_embeddings
from backend.retrieval.vector_store import store_embeddings


def index_repository(repository_id: str) -> dict:
    """
    Load generated code chunks, create embeddings,
    and store them in ChromaDB.
    """

    # Locate the JSON file created in Phase 5
    chunks_file = (
        STORAGE_DIR
        / "code_chunks"
        / f"{repository_id}.json"
    )

    if not chunks_file.exists():
        raise FileNotFoundError(
            "Code chunks not found. Run repository parsing first."
        )

    chunks = json.loads(
        chunks_file.read_text(encoding="utf-8")
    )

    if not chunks:
        raise ValueError(
            "No code chunks available for indexing."
        )

    # Generate embeddings in manageable batches
    all_embeddings = []

    batch_size = 32

    for start in range(0, len(chunks), batch_size):

        batch = chunks[start:start + batch_size]

        texts = [
            chunk["content"]
            for chunk in batch
        ]

        embeddings = generate_embeddings(texts)

        all_embeddings.extend(embeddings)

    # Store vectors and metadata in ChromaDB
    result = store_embeddings(
        repository_id,
        chunks,
        all_embeddings
    )

    return {
        "repository_id": repository_id,
        "total_chunks": len(chunks),
        "embedding_dimension": len(all_embeddings[0]),
        "indexed_chunks": result["stored_chunks"],
        "collection_name": result["collection_name"],
        "status": "indexed"
    }
