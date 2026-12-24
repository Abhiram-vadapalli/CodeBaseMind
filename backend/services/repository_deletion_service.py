import logging
import shutil

from backend.config import DATA_DIR
from backend.database.connection import SessionLocal
from backend.database.models import Repository
from backend.database.repository_ownership import RepositoryOwnership
from backend.retrieval.vector_store import client

from backend.services.repository_management_service import (
    METADATA_DIR,
    CHUNKS_DIR,
    validate_repository_id,
)

logger = logging.getLogger(__name__)


def validate_removal_path(path, parent):

    if (
        path.is_symlink()
        or path.resolve().parent != parent.resolve()
    ):
        raise RuntimeError("Unsafe project storage path.")

    if hasattr(path, "is_junction") and path.is_junction():
        raise RuntimeError("Unsafe project storage junction.")


def delete_repository(repository_id: str) -> dict:

    repository_id = validate_repository_id(repository_id)

    repository_path = DATA_DIR / repository_id
    metadata_path = METADATA_DIR / f"{repository_id}.json"
    chunks_path = CHUNKS_DIR / f"{repository_id}.json"

    # Validate storage paths.

    validate_removal_path(repository_path, DATA_DIR)
    validate_removal_path(metadata_path, METADATA_DIR)
    validate_removal_path(chunks_path, CHUNKS_DIR)

    if repository_path.exists() and not repository_path.is_dir():
        raise RuntimeError("Invalid project directory.")

    for path in (metadata_path, chunks_path):
        if path.exists() and not path.is_file():
            raise RuntimeError("Invalid project artifact.")

    deleted_items = []

    # 1. Delete repository database records.

    with SessionLocal() as db:
        try:
            repository = db.get(Repository, repository_id)

            if repository is not None:
                db.delete(repository)
                db.commit()

                deleted_items.append("database_records")

        except Exception:
            db.rollback()
            raise

    # 2. Delete ChromaDB collection.

    collection_names = {
        item if isinstance(item, str) else item.name
        for item in client.list_collections()
    }

    if repository_id in collection_names:
        client.delete_collection(name=repository_id)
        deleted_items.append("embeddings")

    # 3. Delete parsed code chunks.

    if chunks_path.exists():
        chunks_path.unlink()
        deleted_items.append("code_chunks")

    # 4. Delete repository files.

    if repository_path.exists():
        shutil.rmtree(repository_path)
        deleted_items.append("repository_files")

    # 5. Delete repository metadata.

    if metadata_path.exists():
        metadata_path.unlink()
        deleted_items.append("repository_metadata")

    # 6. Delete repository ownership.

    with SessionLocal() as db:
        try:
            ownership = db.get(
                RepositoryOwnership,
                repository_id
            )

            if ownership is not None:
                db.delete(ownership)
                db.commit()

                deleted_items.append("repository_ownership")

        except Exception:
            db.rollback()
            raise

    logger.info(
        "Project removed: %s; items: %s",
        repository_id,
        deleted_items
    )

    return {
        "repository_id": repository_id,
        "status": "deleted",
        "message": "Project removed successfully.",
        "deleted_items": deleted_items,
    }