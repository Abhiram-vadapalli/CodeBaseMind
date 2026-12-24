import json
import os
import re
import shutil
import subprocess
import tempfile

from pathlib import Path

from backend.config import STORAGE_DIR

from backend.analysis.git_history_extractor import (
    extract_git_history
)


MAX_HISTORY_DEPTH = 100
CLONE_TIMEOUT = 120
MAX_REPOSITORY_SIZE_KB = 50 * 1024


def load_repository_metadata(
    repository_id: str
) -> dict:

    if not re.fullmatch(
        r"repo_[a-f0-9]{32}",
        repository_id
    ):
        raise ValueError("Invalid repository ID.")

    metadata_path = (
        STORAGE_DIR
        / "repository_metadata"
        / f"{repository_id}.json"
    )

    if not metadata_path.exists():
        raise FileNotFoundError(
            "Repository metadata not found."
        )

    metadata = json.loads(
        metadata_path.read_text(encoding="utf-8")
    )

    if metadata.get("source") != "github":
        raise ValueError(
            "Git history retrieval requires a GitHub import."
        )

    return metadata


def clone_github_history(
    repository_id: str
) -> dict:

    import requests

    metadata = load_repository_metadata(
        repository_id
    )

    owner = metadata.get("github_owner", "")
    repository = metadata.get("github_repository", "")
    branch = metadata.get("branch", "")

    # Validate repository information
    if not re.fullmatch(
        r"[A-Za-z0-9-]+", owner
    ):
        raise ValueError("Invalid GitHub owner.")

    if (
        not re.fullmatch(
            r"[A-Za-z0-9_.-]+", repository
        )
        or repository in {".", ".."}
    ):
        raise ValueError("Invalid GitHub repository name.")

    if not branch or branch.startswith("-"):
        raise ValueError("Invalid branch name.")

    github_url = (
        f"https://github.com/{owner}/{repository}.git"
    )

    # Verify repository details before cloning
    api_url = (
        f"https://api.github.com/repos/"
        f"{owner}/{repository}"
    )

    response = requests.get(
        api_url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "CodebaseMind"
        },
        timeout=(10, 30),
        allow_redirects=False
    )

    if response.status_code != 200:
        raise ValueError(
            "Unable to verify the GitHub repository."
        )

    repository_info = response.json()

    if repository_info.get("private"):
        raise ValueError(
            "Private repositories are not supported."
        )

    repository_size = repository_info.get("size")

    if (
        not isinstance(repository_size, int)
        or repository_size > MAX_REPOSITORY_SIZE_KB
    ):
        raise ValueError(
            "Repository exceeds the allowed size estimate."
        )

    git_executable = shutil.which("git")

    if not git_executable:
        raise RuntimeError(
            "Git is not installed or available in PATH."
        )

    # Create separate Git history storage
    git_storage = (
        STORAGE_DIR / "git_repositories"
    ).resolve()

    git_storage.mkdir(
        parents=True,
        exist_ok=True
    )

    git_repository_path = (
        git_storage / repository_id
    )

    if git_repository_path.exists():
        raise ValueError(
            "Git history has already been downloaded."
        )

    # Isolate Git from inherited configuration
    environment = {
        key: value
        for key, value in os.environ.items()
        if not key.upper().startswith("GIT_")
    }

    environment["GIT_TERMINAL_PROMPT"] = "0"
    environment["GIT_CONFIG_NOSYSTEM"] = "1"
    environment["GIT_CONFIG_GLOBAL"] = os.devnull
    environment["GIT_LFS_SKIP_SMUDGE"] = "1"

    # Clone into a temporary directory first
    with tempfile.TemporaryDirectory(
        dir=git_storage
    ) as temporary_directory:

        temporary_path = (
            Path(temporary_directory) / "repository"
        )

        command = [
            git_executable,
            "-c", "protocol.allow=never",
            "-c", "protocol.https.allow=always",
            "-c", "http.followRedirects=false",
            "-c", "credential.helper=",
            "clone",
            "--bare",
            "--depth", str(MAX_HISTORY_DEPTH),
            "--single-branch",
            "--no-tags",
            "--branch", branch,
            "--",
            github_url,
            str(temporary_path)
        ]

        try:
            subprocess.run(
                command,
                check=True,
                capture_output=True,
                text=True,
                timeout=CLONE_TIMEOUT,
                env=environment
            )

        except subprocess.TimeoutExpired as error:
            raise RuntimeError(
                "Git history download timed out."
            ) from error

        except subprocess.CalledProcessError as error:
            raise RuntimeError(
                "Unable to clone GitHub history."
            ) from error

        # Verify that history can be extracted
        history = extract_git_history(
            repository_path=temporary_path,
            max_commits=MAX_HISTORY_DEPTH
        )

        if not history["commits"]:
            raise ValueError(
                "No Git commits were found."
            )

        # Move the verified clone to permanent storage
        temporary_path.rename(
            git_repository_path
        )

    # Update repository metadata
    metadata["git_history_available"] = True

    metadata["git_history_depth"] = (
        MAX_HISTORY_DEPTH
    )

    metadata["git_history_total_commits"] = (
        history["total_commits"]
    )

    metadata["git_history_head"] = (
        history["commits"][0]["commit_hash"]
    )

    metadata["git_history_snapshot_verified"] = False

    metadata_path = (
        STORAGE_DIR
        / "repository_metadata"
        / f"{repository_id}.json"
    )

    metadata_path.write_text(
        json.dumps(metadata, indent=4),
        encoding="utf-8"
    )

    return {
        "repository_id": repository_id,
        "github_url": github_url,
        "branch": history["branch"],
        "git_history_available": True,
        "git_repository_path": str(
            git_repository_path
        ),
        "history_depth": MAX_HISTORY_DEPTH,
        "total_commits": history["total_commits"],
        "snapshot_verified": False,
        "commits": history["commits"]
    }