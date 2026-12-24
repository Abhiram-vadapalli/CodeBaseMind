
import json
import logging
import re

from backend.config import DATA_DIR, STORAGE_DIR
from backend.retrieval.vector_store import client


logger = logging.getLogger(__name__)


METADATA_DIR = STORAGE_DIR / "repository_metadata"

CHUNKS_DIR = STORAGE_DIR / "code_chunks"

REPOSITORY_ID_PATTERN = re.compile(
    r"repo_[a-f0-9]{32}"
)


def validate_repository_id(repository_id: str) -> str:
    """
    Validate repository IDs to prevent unsafe paths.
    """

    if not REPOSITORY_ID_PATTERN.fullmatch(repository_id):

        raise ValueError(
            "Invalid repository ID."
        )

    return repository_id


def get_repository_metadata(repository_id: str) -> dict:
    """
    Retrieve persisted repository metadata.
    """

    validate_repository_id(repository_id)

    repository_path = DATA_DIR / repository_id

    metadata_path = (
        METADATA_DIR / f"{repository_id}.json"
    )

    if (
        not repository_path.is_dir()
        or repository_path.is_symlink()
        or not repository_path.resolve().is_relative_to(
            DATA_DIR.resolve()
        )
    ):
        raise FileNotFoundError(
            "Repository directory not found."
        )

    if (
        not metadata_path.is_file()
        or metadata_path.is_symlink()
        or not metadata_path.resolve().is_relative_to(
            METADATA_DIR.resolve()
        )
    ):
        raise FileNotFoundError(
            "Repository metadata not found."
        )

    metadata = json.loads(
        metadata_path.read_text(
            encoding="utf-8"
        )
    )

    if not isinstance(metadata, dict):
        raise RuntimeError(
            "Invalid repository metadata."
        )

    if metadata.get("repository_id") != repository_id:
        raise RuntimeError(
            "Repository metadata ID mismatch."
        )

    return metadata


def get_repository_chunks(repository_id: str):
    """
    Read saved chunks without modifying them.

    Returns None when parsing has not been performed.
    """

    validate_repository_id(repository_id)

    chunks_path = (
        CHUNKS_DIR / f"{repository_id}.json"
    )

    if not chunks_path.exists():
        return None

    if (
        not chunks_path.is_file()
        or chunks_path.is_symlink()
        or not chunks_path.resolve().is_relative_to(
            CHUNKS_DIR.resolve()
        )
    ):
        raise RuntimeError(
            "Invalid repository chunks path."
        )

    chunks = json.loads(
        chunks_path.read_text(
            encoding="utf-8"
        )
    )

    if not isinstance(chunks, list):
        raise RuntimeError(
            "Invalid repository chunk structure."
        )

    return chunks


def inspect_repository_index(
    repository_id: str,
    chunks: list
) -> dict:
    """
    Verify whether the existing ChromaDB collection
    matches the currently saved code chunks.

    This function does not create collections.
    """

    validate_repository_id(repository_id)

    expected_chunks = {}

    for chunk in chunks:

        if not isinstance(chunk, dict):
            raise RuntimeError(
                "Invalid code chunk."
            )

        chunk_id = chunk.get("chunk_id")
        content = chunk.get("content")

        if (
            not isinstance(chunk_id, str)
            or not chunk_id
            or not isinstance(content, str)
        ):
            raise RuntimeError(
                "Invalid chunk ID or content."
            )

        if chunk_id in expected_chunks:
            raise RuntimeError(
                "Duplicate chunk IDs detected."
            )

        expected_chunks[chunk_id] = chunk

    collection_name = repository_id.lower()

    # Support ChromaDB versions that return either
    # collection names or collection objects.
    collection_names = {
        item if isinstance(item, str) else item.name
        for item in client.list_collections()
    }

    if collection_name not in collection_names:

        return {
            "collection_exists": False,
            "indexed_chunks": 0,
            "matched_chunks": 0,
            "is_indexed": False
        }

    # Read an existing collection.
    # Do not use get_or_create_collection().
    collection = client.get_collection(
        name=collection_name
    )

    indexed_count = collection.count()

    matched_count = 0

    chunk_ids = list(expected_chunks.keys())

    batch_size = 100

    for start in range(
        0,
        len(chunk_ids),
        batch_size
    ):

        batch_ids = chunk_ids[
            start:start + batch_size
        ]

        result = collection.get(
            ids=batch_ids,
            include=[
                "documents",
                "metadatas"
            ]
        )

        stored_ids = result.get("ids") or []

        documents = result.get("documents") or []

        metadatas = result.get("metadatas") or []

        for chunk_id, document, metadata in zip(
            stored_ids,
            documents,
            metadatas
        ):

            expected = expected_chunks.get(chunk_id)

            if expected is None:
                continue

            expected_metadata = {
                "repository_id": repository_id,
                "file_path": str(expected["file_path"]),
                "symbol_name": str(expected["symbol_name"]),
                "symbol_type": str(expected["symbol_type"]),
                "language": str(expected["language"]),
                "start_line": int(expected["start_line"]),
                "end_line": int(expected["end_line"]),
                "part_number": int(expected["part_number"])
            }

            metadata_matches = (
                isinstance(metadata, dict)
                and all(
                    metadata.get(key) == value
                    for key, value
                    in expected_metadata.items()
                )
            )

            if (
                document == expected["content"]
                and metadata_matches
            ):
                matched_count += 1

    is_indexed = (
        len(chunks) > 0
        and indexed_count == len(chunks)
        and matched_count == len(chunks)
    )

    return {
        "collection_exists": True,
        "indexed_chunks": indexed_count,
        "matched_chunks": matched_count,
        "is_indexed": is_indexed
    }


def get_repository_status(repository_id: str) -> dict:
    """
    Derive repository processing status from
    persisted metadata, chunks and ChromaDB.
    """

    metadata = get_repository_metadata(
        repository_id
    )

    result = {
        "repository_id": repository_id,
        "repository_name": metadata.get(
            "repository_name",
            repository_id
        ),
        "source": metadata.get("source", "zip"),
        "original_filename": metadata.get(
            "original_filename"
        ),
        "github_url": metadata.get("github_url"),
        "github_owner": metadata.get("github_owner"),
        "github_repository": metadata.get(
            "github_repository"
        ),
        "branch": metadata.get("branch"),
        "file_count": metadata.get("file_count", 0),
        "total_files": metadata.get("file_count", 0),
        "extracted_bytes": metadata.get(
            "extracted_bytes",
            0
        ),
        "status": "uploaded",
        "is_parsed": False,
        "is_indexed": False,
        "ready_for_rag": False,
        "total_chunks": 0,
        "indexed_chunks": 0,
        "matched_chunks": 0,
        "collection_exists": False,
        "warnings": []
    }

    try:

        chunks = get_repository_chunks(
            repository_id
        )

        # No saved chunk artifact.
        if chunks is None:

            result["warnings"].append(
                "Repository parsing is required."
            )

            return result

        result["is_parsed"] = True

        result["total_chunks"] = len(chunks)

        # Parsing produced no usable chunks.
        if not chunks:

            result["status"] = "no_chunks"

            result["warnings"].append(
                "No usable code chunks were generated."
            )

            return result

        result["status"] = "parsed"

        # Inspect the existing vector index.
        index_status = inspect_repository_index(
            repository_id,
            chunks
        )

        result.update(index_status)

        if result["is_indexed"]:

            result["status"] = "indexed"

            result["ready_for_rag"] = True

        elif result["indexed_chunks"] > 0:

            result["status"] = "partially_indexed"

            result["warnings"].append(
                "The vector index does not match "
                "the current code chunks. "
                "Re-indexing is required."
            )

        else:

            result["warnings"].append(
                "Embedding generation and indexing "
                "are required."
            )

    except Exception:

        logger.exception(
            "Repository status inspection failed: %s",
            repository_id
        )

        result["status"] = "error"

        result["is_indexed"] = False

        result["ready_for_rag"] = False

        result["warnings"].append(
            "Unable to verify repository processing "
            "artifacts."
        )

    return result


def list_repositories(
    allowed_repository_ids: set[str]
) -> dict:
    """
    Discover repositories owned by the authenticated user.
    """

    if not METADATA_DIR.exists():

        return {
            "total_repositories": 0,
            "indexed_repositories": 0,
            "repositories": [],
            "warnings": []
        }

    repositories = []
    warnings = []

    metadata_files = sorted(
        METADATA_DIR.glob("repo_*.json"),
        key=lambda path: path.name
    )

    for metadata_file in metadata_files:

        repository_id = metadata_file.stem

        if repository_id not in allowed_repository_ids:
            continue

        if not REPOSITORY_ID_PATTERN.fullmatch(
            repository_id
        ):
            continue

        try:

            repository = get_repository_status(
                repository_id
            )

            repositories.append(repository)

        except Exception:

            logger.exception(
                "Unable to load repository: %s",
                repository_id
            )

            warnings.append(
                f"Unable to load repository "
                f"{repository_id}."
            )

    repositories.sort(
        key=lambda item: (
            str(item["repository_name"]).casefold(),
            item["repository_id"]
        )
    )

    indexed_count = sum(
        1
        for repository in repositories
        if repository["is_indexed"]
    )

    return {
        "total_repositories": len(repositories),
        "indexed_repositories": indexed_count,
        "repositories": repositories,
        "warnings": warnings
    }