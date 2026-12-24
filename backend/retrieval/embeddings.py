import os

from functools import lru_cache


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

EMBEDDING_BACKEND = os.getenv(
    "EMBEDDING_BACKEND",
    "sentence-transformers"
).strip().lower()


# ==========================================
# Load Embedding Model
# ==========================================

@lru_cache(maxsize=1)
def get_embedding_model():

    if EMBEDDING_BACKEND == "onnx":

        from chromadb.utils.embedding_functions import (
            ONNXMiniLM_L6_V2
        )

        return ONNXMiniLM_L6_V2()

    if EMBEDDING_BACKEND == "sentence-transformers":

        from sentence_transformers import SentenceTransformer

        return SentenceTransformer(
            MODEL_NAME,
            device="cpu"
        )

    raise ValueError(
        f"Unsupported embedding backend: {EMBEDDING_BACKEND}"
    )


# ==========================================
# Generate Code Embeddings
# ==========================================

def generate_embeddings(
    texts: list[str]
) -> list[list[float]]:

    if not texts:
        return []

    model = get_embedding_model()

    if EMBEDDING_BACKEND == "onnx":

        results = []

        batch_size = 8

        for start in range(0, len(texts), batch_size):

            batch = texts[start:start + batch_size]

            embeddings = model(batch)

            results.extend(
                [float(value) for value in embedding]
                for embedding in embeddings
            )

        return results

    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=False,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return embeddings.tolist()


# ==========================================
# Generate Query Embedding
# ==========================================

def generate_query_embedding(
    query: str
) -> list[float]:

    return generate_embeddings([query])[0]