
from datetime import datetime

from sqlalchemy import select

from backend.config import STORAGE_DIR

from backend.database.connection import SessionLocal

from backend.database.models import (
    Repository,
    GitCommit,
    CommitFileChange
)

from backend.services.git_history_service import (
    load_repository_metadata
)

from backend.analysis.git_history_extractor import (
    extract_git_history
)

from backend.analysis.commit_analyzer import (
    analyze_commit
)


MAX_COMMITS = 100


def store_repository_history(
    repository_id: str
) -> dict:
    """
    Store repository metadata, Git commits and
    file-level changes in PostgreSQL.
    """

    # Load existing repository metadata
    metadata = load_repository_metadata(
        repository_id
    )

    if not metadata.get("git_history_available"):
        raise ValueError(
            "Git history is not available. "
            "Download GitHub history first."
        )

    git_repository_path = (
        STORAGE_DIR
        / "git_repositories"
        / repository_id
    )

    if not git_repository_path.is_dir():
        raise FileNotFoundError(
            "Downloaded Git repository not found."
        )

    # Extract commit history
    history = extract_git_history(
        repository_path=git_repository_path,
        max_commits=MAX_COMMITS
    )

    commits = history["commits"]

    if not commits:
        raise ValueError(
            "No Git commits were found."
        )

    inserted_commits = 0
    skipped_commits = 0
    inserted_file_changes = 0

    # Open database transaction
    with SessionLocal.begin() as db:

        # Check whether repository already exists
        repository = db.get(
            Repository,
            repository_id
        )

        if repository is None:

            repository = Repository(
                repository_id=repository_id,
                repository_name=metadata[
                    "repository_name"
                ],
                source=metadata.get("source", "github")
            )

            db.add(repository)

        # Update repository metadata
        repository.github_url = metadata.get(
            "github_url"
        )

        repository.branch = metadata.get(
            "branch"
        )

        repository.git_history_available = True

        repository.snapshot_commit = metadata.get(
            "commit_sha"
        )

        repository.snapshot_verified = bool(
            metadata.get("commit_sha")
            and metadata.get(
                "git_history_snapshot_verified",
                False
            )
        )

        db.flush()

        # Store each Git commit
        for commit_data in commits:

            commit_hash = commit_data[
                "commit_hash"
            ]

            existing_commit = db.scalar(
                select(GitCommit).where(
                    GitCommit.repository_id
                    == repository_id,

                    GitCommit.commit_hash
                    == commit_hash
                )
            )

            if existing_commit is not None:

                skipped_commits += 1
                continue

            # Analyze file-level changes
            analysis = analyze_commit(
                repository_path=git_repository_path,
                commit_hash=commit_hash
            )

            # Create commit database record
            commit_record = GitCommit(

                repository_id=repository_id,

                commit_hash=commit_hash,

                short_hash=commit_data[
                    "short_hash"
                ],

                author_name=commit_data[
                    "author_name"
                ],

                message=commit_data[
                    "message"
                ],

                commit_date=datetime.fromisoformat(
                    commit_data["commit_date"]
                ),

                parent_commits=commit_data[
                    "parent_commits"
                ],

                total_changed_files=analysis[
                    "total_changed_files"
                ],

                total_insertions=analysis[
                    "total_insertions"
                ],

                total_deletions=analysis[
                    "total_deletions"
                ]
            )

            db.add(commit_record)

            # Generate the commit's database ID
            db.flush()

            # Map file paths to their statistics
            statistics_map = {
                item["file_path"]: item
                for item in analysis["file_statistics"]
            }

            # Store individual file changes
            for change in analysis["changed_files"]:

                file_path = change["file_path"]

                statistics = statistics_map.get(
                    file_path,
                    {}
                )

                file_change = CommitFileChange(

                    commit_id=commit_record.id,

                    file_path=file_path,

                    old_path=change.get("old_path"),

                    new_path=change.get("new_path"),

                    change_type=change["change_type"],

                    insertions=statistics.get(
                        "insertions"
                    ),

                    deletions=statistics.get(
                        "deletions"
                    )
                )

                db.add(file_change)

                inserted_file_changes += 1

            inserted_commits += 1

    # Transaction is committed automatically
    return {
        "status": "success",
        "repository_id": repository_id,
        "repository_name": metadata[
            "repository_name"
        ],
        "branch": history["branch"],
        "total_extracted_commits": len(commits),
        "inserted_commits": inserted_commits,
        "skipped_existing_commits": skipped_commits,
        "inserted_file_changes": inserted_file_changes
    }


def get_repository_history(
    repository_id: str,
    limit: int = 100
) -> dict:
    """
    Retrieve stored repository history
    directly from PostgreSQL.
    """

    if not 1 <= limit <= 1000:
        raise ValueError(
            "Limit must be between 1 and 1000."
        )

    with SessionLocal() as db:

        repository = db.get(
            Repository,
            repository_id
        )

        if repository is None:
            raise FileNotFoundError(
                "Repository memory not found."
            )

        commits = db.scalars(
            select(GitCommit)
            .where(
                GitCommit.repository_id
                == repository_id
            )
            .order_by(
                GitCommit.commit_date.desc(),
                GitCommit.id.desc()
            )
            .limit(limit)
        ).all()

        commit_results = []

        for commit in commits:

            file_changes = []

            for change in commit.file_changes:

                file_changes.append({
                    "file_path": change.file_path,
                    "old_path": change.old_path,
                    "new_path": change.new_path,
                    "change_type": change.change_type,
                    "insertions": change.insertions,
                    "deletions": change.deletions
                })

            commit_results.append({

                "commit_hash": commit.commit_hash,

                "short_hash": commit.short_hash,

                "author_name": commit.author_name,

                "message": commit.message,

                "commit_date": (
                    commit.commit_date.isoformat()
                ),

                "parent_commits": (
                    commit.parent_commits
                ),

                "total_changed_files": (
                    commit.total_changed_files
                ),

                "total_insertions": (
                    commit.total_insertions
                ),

                "total_deletions": (
                    commit.total_deletions
                ),

                "file_changes": file_changes
            })

        return {
            "repository_id": repository_id,
            "repository_name": (
                repository.repository_name
            ),
            "github_url": repository.github_url,
            "branch": repository.branch,
            "snapshot_verified": (
                repository.snapshot_verified
            ),
            "returned_commits": len(commit_results),
            "commits": commit_results
        }
