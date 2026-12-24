
import json
import re

from rank_bm25 import BM25Okapi
from backend.config import STORAGE_DIR


def tokenize_text(text: str) -> list:
    return re.findall(r"[A-Za-z_][A-Za-z0-9_]*|\d+", text.lower())


def load_repository_chunks(repository_id: str) -> list:
    chunks_file = (
        STORAGE_DIR
        / "code_chunks"
        / f"{repository_id}.json"
    )

    if not chunks_file.exists():
        raise FileNotFoundError(
            "Repository chunks not found. Parse the repository first."
        )

    with open(chunks_file, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    if not chunks:
        raise ValueError("No chunks available for keyword search.")

    return chunks


def keyword_search(
    repository_id: str,
    query: str,
    top_k: int = 5
) -> list:

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if not 1 <= top_k <= 20:
        raise ValueError("top_k must be between 1 and 20.")

    chunks = load_repository_chunks(repository_id)

    tokenized_documents = []

    for chunk in chunks:

        searchable_text = " ".join([
            chunk.get("symbol_name", ""),
            chunk.get("file_path", ""),
            chunk.get("content", "")
        ])

        tokens = tokenize_text(searchable_text)

        if tokens:
            tokenized_documents.append((chunk, tokens))

    if not tokenized_documents:
        return []

    bm25 = BM25Okapi([
        tokens for _, tokens in tokenized_documents
    ])

    tokenized_query = tokenize_text(query)

    if not tokenized_query:
        return []

    scores = bm25.get_scores(tokenized_query)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda index: scores[index],
        reverse=True
    )

    results = []

    for index in ranked_indices:

        score = float(scores[index])

        if score <= 0:
            continue

        result = tokenized_documents[index][0].copy()
        result["bm25_score"] = score

        results.append(result)

        if len(results) >= top_k:
            break

    return results
