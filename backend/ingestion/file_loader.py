
from pathlib import Path

from backend.config import DATA_DIR

from backend.ingestion.file_filter import (
    is_ignored_directory,
    is_supported_file,
    is_file_size_valid,
    get_language,
)


def load_repository_files(repository_id: str) -> list:
    """
    Read supported files from an imported repository.

    Returns a list of dictionaries containing:
    file path, language, size, and content.
    """

    # Validate repository ID to prevent path traversal
    if (
        not repository_id.startswith("repo_")
        or "/" in repository_id
        or "\\" in repository_id
        or ".." in repository_id
    ):
        raise ValueError("Invalid repository ID.")

    repository_path = (DATA_DIR / repository_id).resolve()
    repositories_root = DATA_DIR.resolve()

    if not repository_path.is_relative_to(repositories_root):
        raise ValueError("Invalid repository path.")

    if not repository_path.exists() or not repository_path.is_dir():
        raise FileNotFoundError("Repository not found.")

    loaded_files = []

    for current_directory, directories, filenames in __import__("os").walk(
        repository_path,
        followlinks=False
    ):

        current_path = Path(current_directory)

        # Avoid unnecessary directories
        directories[:] = [
            directory
            for directory in directories
            if not is_ignored_directory(directory)
            and not (current_path / directory).is_symlink()
        ]

        for filename in filenames:

            file_path = current_path / filename

            # Do not read symbolic links
            if file_path.is_symlink():
                continue

            if not is_supported_file(file_path):
                continue

            if not is_file_size_valid(file_path):
                continue

            try:
                content = file_path.read_text(
                    encoding="utf-8",
                    errors="replace"
                )

                relative_path = file_path.relative_to(
                    repository_path
                ).as_posix()

                loaded_files.append({
                    "file_path": relative_path,
                    "language": get_language(file_path),
                    "file_size": file_path.stat().st_size,
                    "content": content,
                })

            except (OSError, UnicodeError):
                continue

    return loaded_files
