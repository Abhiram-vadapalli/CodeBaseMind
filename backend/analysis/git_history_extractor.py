from pathlib import Path
from datetime import timezone

from git import Repo
from git.exc import InvalidGitRepositoryError, NoSuchPathError


def extract_git_history(
    repository_path: str | Path,
    max_commits: int = 100
) -> dict:
    """
    Extract commit history from a trusted local
    Git repository without executing repository code.
    """

    repository_path = Path(repository_path).resolve()

    if not repository_path.is_dir():
        raise FileNotFoundError(
            "Git repository path not found."
        )

    if not 1 <= max_commits <= 1000:
        raise ValueError(
            "max_commits must be between 1 and 1000."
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
            "The provided path is not a valid Git repository."
        ) from error

    try:

        commits = []

        if not repo.head.is_valid():
            return {
                "repository_path": str(repository_path),
                "branch": None,
                "total_commits": 0,
                "commits": []
            }

        for commit in repo.iter_commits(
            "HEAD",
            max_count=max_commits
        ):

            commits.append({
                "commit_hash": commit.hexsha,

                "short_hash": commit.hexsha[:7],

                "author_name": commit.author.name,

                "commit_date": (
                    commit.committed_datetime
                    .astimezone(timezone.utc)
                    .isoformat()
                ),

                "message": commit.message.strip(),

                "parent_commits": [
                    parent.hexsha
                    for parent in commit.parents
                ]
            })

        branch = (
            None
            if repo.head.is_detached
            else repo.active_branch.name
        )

        return {
            "repository_path": str(repository_path),
            "branch": branch,
            "total_commits": len(commits),
            "commits": commits
        }

    finally:
        repo.close()