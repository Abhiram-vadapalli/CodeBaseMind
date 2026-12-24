
import asyncio
import tempfile
from pathlib import Path
from urllib.parse import quote, urlparse

import requests
from fastapi import HTTPException, UploadFile

from backend.ingestion.repository_upload import save_uploaded_repository
import json

from backend.config import STORAGE_DIR


MAX_GITHUB_ARCHIVE_SIZE = 50 * 1024 * 1024  # 50 MB


def parse_github_url(repo_url: str) -> tuple[str, str]:
    """
    Accept only standard public GitHub repository URLs.
    Example: https://github.com/owner/repository
    """

    parsed_url = urlparse(repo_url.strip())

    if parsed_url.scheme != "https" or parsed_url.hostname != "github.com":
        raise HTTPException(
            status_code=400,
            detail="Please provide a valid HTTPS GitHub repository URL."
        )

    parts = [part for part in parsed_url.path.strip("/").split("/") if part]

    if len(parts) != 2:
        raise HTTPException(
            status_code=400,
            detail="Use this URL format: https://github.com/owner/repository"
        )

    owner, repository = parts

    if repository.endswith(".git"):
        repository = repository[:-4]

    if not owner or not repository:
        raise HTTPException(
            status_code=400,
            detail="GitHub owner or repository name is missing."
        )

    return owner, repository


def download_github_archive(
    repo_url: str,
    branch: str = ""
) -> tuple[Path, str, str, str]:
    """
    Download a public GitHub repository as a ZIP archive.
    This function runs in a worker thread.
    """

    owner, repository = parse_github_url(repo_url)

    api_url = (
        f"https://api.github.com/repos/{owner}/{repository}"
    )

    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "CodebaseMind"
    }

    try:
        # Get repository details and default branch
        response = requests.get(
            api_url,
            headers=headers,
            timeout=(10, 30)
        )

        if response.status_code == 404:
            raise HTTPException(
                status_code=404,
                detail="GitHub repository not found or not publicly accessible."
            )

        response.raise_for_status()

        repository_info = response.json()

        if repository_info.get("private"):
            raise HTTPException(
                status_code=400,
                detail="Private repositories are not supported yet."
            )

        selected_branch = branch.strip() or repository_info.get("default_branch")

        if not selected_branch:
            raise HTTPException(
                status_code=400,
                detail="Could not determine the repository's default branch."
            )

        encoded_branch = quote(selected_branch, safe="")

        archive_url = (
            f"https://api.github.com/repos/{owner}/"
            f"{repository}/zipball/{encoded_branch}"
        )

        # Download the ZIP archive
        archive_response = requests.get(
            archive_url,
            headers=headers,
            stream=True,
            timeout=(10, 60)
        )

        archive_response.raise_for_status()

        # Only accept GitHub's archive download host after redirects
        final_host = urlparse(archive_response.url).hostname

        if final_host != "codeload.github.com":
            archive_response.close()

            raise HTTPException(
                status_code=400,
                detail="Unexpected GitHub archive download location."
            )

        content_length = archive_response.headers.get("Content-Length")

        if content_length and int(content_length) > MAX_GITHUB_ARCHIVE_SIZE:
            archive_response.close()

            raise HTTPException(
                status_code=413,
                detail="GitHub repository archive exceeds the 50 MB limit."
            )

        temp_file = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".zip"
        )

        archive_path = Path(temp_file.name)
        downloaded_bytes = 0

        try:
            with temp_file:
                for chunk in archive_response.iter_content(
                    chunk_size=1024 * 1024
                ):
                    if not chunk:
                        continue

                    downloaded_bytes += len(chunk)

                    if downloaded_bytes > MAX_GITHUB_ARCHIVE_SIZE:
                        raise HTTPException(
                            status_code=413,
                            detail="GitHub repository archive exceeds the 50 MB limit."
                        )

                    temp_file.write(chunk)

        except Exception:
            archive_path.unlink(missing_ok=True)
            raise

        finally:
            archive_response.close()

        if downloaded_bytes == 0:
            archive_path.unlink(missing_ok=True)

            raise HTTPException(
                status_code=400,
                detail="GitHub returned an empty repository archive."
            )

        return archive_path, owner, repository, selected_branch

    except HTTPException:
        raise

    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Unable to download the GitHub repository. Please try again."
        )

    except (ValueError, KeyError):
        raise HTTPException(
            status_code=502,
            detail="GitHub returned an invalid repository response."
        )


async def import_github_repository(
    repo_url: str,
    branch: str = ""
) -> dict:
    """
    Download a public GitHub repository,
    securely extract its source code,
    and persist GitHub metadata.
    """

    archive_path = None

    try:

        # Download repository archive
        (
            archive_path,
            owner,
            repository,
            selected_branch
        ) = await asyncio.to_thread(
            download_github_archive,
            repo_url,
            branch
        )

        # Use the existing secure ZIP upload service
        with archive_path.open("rb") as archive_file:

            upload_file = UploadFile(
                file=archive_file,
                filename=f"{owner}_{repository}.zip"
            )

            result = await save_uploaded_repository(
                upload_file
            )

        # Add GitHub repository information
        result["source"] = "github"

        result["github_url"] = (
            f"https://github.com/{owner}/{repository}"
        )

        result["github_owner"] = owner
        result["github_repository"] = repository
        result["branch"] = selected_branch

        # Git history has not been retrieved yet
        result["git_history_available"] = False

        # Locate the existing metadata file
        metadata_dir = (
            STORAGE_DIR / "repository_metadata"
        )

        metadata_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        metadata_path = (
            metadata_dir
            / f"{result['repository_id']}.json"
        )

        # Persist the updated metadata
        metadata_path.write_text(
            json.dumps(result, indent=4),
            encoding="utf-8"
        )

        return result

    finally:

        if archive_path and archive_path.exists():

            archive_path.unlink()
