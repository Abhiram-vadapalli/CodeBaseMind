
from collections import Counter

from backend.services.repository_memory_service import (
    get_repository_history
)


def analyze_repository_history(
    repository_id: str,
    limit: int = 100
) -> dict:

    if not 1 <= limit <= 1000:
        raise ValueError(
            "Limit must be between 1 and 1000."
        )

    history = get_repository_history(
        repository_id=repository_id,
        limit=limit
    )

    commits = history["commits"]

    contributors = Counter()
    file_activity = Counter()
    change_types = Counter()
    monthly_activity = Counter()

    total_insertions = 0
    total_deletions = 0

    timeline = []

    for commit in commits:

        author = commit["author_name"]
        contributors[author] += 1

        commit_date = commit["commit_date"]
        month = commit_date[:7]

        monthly_activity[month] += 1

        total_insertions += (
            commit.get("total_insertions") or 0
        )

        total_deletions += (
            commit.get("total_deletions") or 0
        )

        changed_files = []

        for change in commit.get("file_changes", []):

            file_path = change["file_path"]
            change_type = change["change_type"]

            file_activity[file_path] += 1
            change_types[change_type] += 1

            changed_files.append({
                "file_path": file_path,
                "change_type": change_type
            })

        timeline.append({
            "commit_hash": commit["commit_hash"],
            "short_hash": commit["short_hash"],
            "author": author,
            "date": commit_date,
            "message": commit["message"],
            "changed_files": changed_files
        })

    return {
        "repository_id": repository_id,

        "repository_name": history["repository_name"],

        "branch": history["branch"],

        "snapshot_verified": history["snapshot_verified"],

        "total_analyzed_commits": len(commits),

        "total_contributors": len(contributors),

        "total_unique_changed_files": len(file_activity),

        "total_insertions": total_insertions,

        "total_deletions": total_deletions,

        "contributors": [
            {
                "author": author,
                "commit_count": count
            }
            for author, count
            in contributors.most_common()
        ],

        "most_changed_files": [
            {
                "file_path": path,
                "change_count": count
            }
            for path, count
            in file_activity.most_common(10)
        ],

        "change_type_distribution": dict(change_types),

        "monthly_activity": dict(
            sorted(monthly_activity.items())
        ),

        "latest_commit": (
            timeline[0] if timeline else None
        ),

        "oldest_analyzed_commit": (
            timeline[-1] if timeline else None
        ),

        "timeline": timeline
    }
