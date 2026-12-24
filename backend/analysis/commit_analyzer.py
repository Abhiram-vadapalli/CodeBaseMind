from pathlib import Path

from git import Repo, NULL_TREE
from git.exc import (
    InvalidGitRepositoryError,
    NoSuchPathError,
    BadName,
    BadObject
)


CHANGE_TYPES = {
    "A": "Added",
    "M": "Modified",
    "D": "Deleted",
    "R": "Renamed",
    "C": "Copied",
    "T": "Type Changed"
}


def analyze_commit(
    repository_path: str | Path,
    commit_hash: str
) -> dict:
    """
    Analyze file-level changes introduced
    by a Git commit.
    """

    repository_path = Path(repository_path).resolve()

    if not repository_path.is_dir():
        raise FileNotFoundError(
            "Git repository path not found."
        )

    if not commit_hash or not commit_hash.strip():
        raise ValueError(
            "Commit hash cannot be empty."
        )

    try:
        repo = Repo(
            repository_path,
            search_parent_directories=False
        )

    except (
        InvalidGitRepositoryError,
        NoSuchPathError
    ) as error:

        raise ValueError(
            "Invalid Git repository."
        ) from error

    try:

        # Retrieve the requested commit
        try:
            commit = repo.commit(commit_hash)

        except (BadName, BadObject) as error:

            raise ValueError(
                "Commit not found."
            ) from error

        # Compare against the first parent
        if commit.parents:

            parent = commit.parents[0]

            differences = parent.diff(
                commit,
                create_patch=False
            )

            parent_hash = parent.hexsha

        else:

            # Handle the initial commit
            differences = commit.diff(
                NULL_TREE,
                create_patch=False
            )

            parent_hash = None

        changed_files = []

        for difference in differences:

            change_type = difference.change_type

            changed_files.append({
                "file_path": (
                    difference.b_path
                    or difference.a_path
                ),

                "old_path": difference.a_path,

                "new_path": difference.b_path,

                "change_type": CHANGE_TYPES.get(
                    change_type,
                    "Unknown"
                )
            })

        # Retrieve insertion and deletion statistics
        statistics = commit.stats

        file_statistics = []

        for file_path, stats in statistics.files.items():

            file_statistics.append({
                "file_path": file_path,
                "insertions": stats["insertions"],
                "deletions": stats["deletions"],
                "total_changed_lines": stats["lines"]
            })

        return {
            "commit_hash": commit.hexsha,

            "short_hash": commit.hexsha[:7],

            "message": commit.message.strip(),

            "author_name": commit.author.name,

            "parent_commit": parent_hash,

            "total_parents": len(commit.parents),

            "total_changed_files": len(changed_files),

            "total_insertions": (
                statistics.total["insertions"]
            ),

            "total_deletions": (
                statistics.total["deletions"]
            ),

            "total_changed_lines": (
                statistics.total["lines"]
            ),

            "changed_files": changed_files,

            "file_statistics": file_statistics
        }

    finally:
        repo.close()