
import json
import shutil
import stat
import tempfile
import uuid
import zipfile

from pathlib import Path, PurePosixPath

from fastapi import HTTPException, UploadFile

from backend.config import DATA_DIR, STORAGE_DIR


# Upload and extraction limits
MAX_UPLOAD_SIZE = 50 * 1024 * 1024       # 50 MB
MAX_EXTRACTED_SIZE = 200 * 1024 * 1024   # 200 MB
MAX_FILE_SIZE = 20 * 1024 * 1024         # 20 MB per file
MAX_FILES = 5000

CHUNK_SIZE = 1024 * 1024  # Read 1 MB at a time

# Directories that we don't need to store for code analysis
IGNORED_DIRECTORIES = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
}

# Common sensitive files that should not be stored
SENSITIVE_FILES = {
    ".env",
    "id_rsa",
    "id_ed25519",
}

SENSITIVE_EXTENSIONS = {
    ".pem",
    ".key",
    ".p12",
    ".pfx",
}


def is_sensitive_file(filename: str) -> bool:
    name = filename.lower()
    suffix = Path(name).suffix

    if name in SENSITIVE_FILES:
        return True

    if name.startswith(".env.") and name != ".env.example":
        return True

    return suffix in SENSITIVE_EXTENSIONS


def validate_zip_path(member_name: str) -> PurePosixPath:
    """
    Validate a ZIP member path to prevent path traversal.
    ZIP paths should use forward slashes.
    """

    if not member_name or "\\" in member_name:
        raise HTTPException(
            status_code=400,
            detail="ZIP contains an invalid file path."
        )

    path = PurePosixPath(member_name)

    if path.is_absolute() or ".." in path.parts:
        raise HTTPException(
            status_code=400,
            detail="ZIP contains an unsafe file path."
        )

    # Reject Windows drive paths and alternate data stream syntax
    if any(":" in part for part in path.parts):
        raise HTTPException(
            status_code=400,
            detail="ZIP contains an unsafe file path."
        )

    return path


async def save_uploaded_repository(file: UploadFile) -> dict:
    """
    Validate and safely extract an uploaded repository ZIP file.
    Returns repository information.
    """

    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a .zip file."
        )

    temp_zip_path = None
    repository_path = None

    try:
        # Save the uploaded ZIP temporarily with a size limit
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".zip"
        ) as temp_file:

            temp_zip_path = Path(temp_file.name)
            upload_size = 0

            while True:
                chunk = await file.read(CHUNK_SIZE)

                if not chunk:
                    break

                upload_size += len(chunk)

                if upload_size > MAX_UPLOAD_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="ZIP upload exceeds the 50 MB limit."
                    )

                temp_file.write(chunk)

        if upload_size == 0:
            raise HTTPException(
                status_code=400,
                detail="The uploaded ZIP file is empty."
            )

        # Check whether the uploaded file is a valid ZIP
        if not zipfile.is_zipfile(temp_zip_path):
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is not a valid ZIP archive."
            )

        with zipfile.ZipFile(temp_zip_path, "r") as archive:
            entries = archive.infolist()

            if len(entries) > MAX_FILES:
                raise HTTPException(
                    status_code=400,
                    detail="ZIP contains too many entries."
                )

            # Validate entries and calculate extraction size
            total_size = 0
            files_to_extract = []

            for entry in entries:
                relative_path = validate_zip_path(entry.filename)

                # Reject symbolic links
                unix_mode = entry.external_attr >> 16

                if stat.S_ISLNK(unix_mode):
                    raise HTTPException(
                        status_code=400,
                        detail="ZIP contains a symbolic link."
                    )

                # Reject encrypted entries
                if entry.flag_bits & 0x1:
                    raise HTTPException(
                        status_code=400,
                        detail="Encrypted ZIP files are not supported."
                    )

                if entry.is_dir():
                    continue

                if entry.file_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=400,
                        detail="A file in the ZIP exceeds the 20 MB limit."
                    )

                total_size += entry.file_size

                if total_size > MAX_EXTRACTED_SIZE:
                    raise HTTPException(
                        status_code=400,
                        detail="Extracted repository exceeds the 200 MB limit."
                    )

                # Ignore unnecessary directories
                if any(
                    part.lower() in IGNORED_DIRECTORIES
                    for part in relative_path.parts
                ):
                    continue

                # Skip common sensitive files
                if is_sensitive_file(relative_path.name):
                    continue

                files_to_extract.append((entry, relative_path))

            if not files_to_extract:
                raise HTTPException(
                    status_code=400,
                    detail="No usable files were found in the ZIP archive."
                )

            # Create a unique repository ID
            repository_id = f"repo_{uuid.uuid4().hex}"

            DATA_DIR.mkdir(parents=True, exist_ok=True)

            repository_path = DATA_DIR / repository_id
            repository_path.mkdir(parents=True, exist_ok=False)

            extracted_bytes = 0
            extracted_file_count = 0

            # Extract files manually instead of using extractall()
            for entry, relative_path in files_to_extract:

                destination = (repository_path / Path(*relative_path.parts)).resolve()

                # Confirm the destination stays inside the repository folder
                if not destination.is_relative_to(repository_path.resolve()):
                    raise HTTPException(
                        status_code=400,
                        detail="ZIP contains an unsafe extraction path."
                    )

                destination.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

                with archive.open(entry, "r") as source:
                    with destination.open("wb") as target:

                        actual_file_size = 0

                        while True:
                            chunk = source.read(CHUNK_SIZE)

                            if not chunk:
                                break

                            actual_file_size += len(chunk)
                            extracted_bytes += len(chunk)

                            if actual_file_size > MAX_FILE_SIZE:
                                raise HTTPException(
                                    status_code=400,
                                    detail="A file exceeded the extraction limit."
                                )

                            if extracted_bytes > MAX_EXTRACTED_SIZE:
                                raise HTTPException(
                                    status_code=400,
                                    detail="Repository exceeded the extraction limit."
                                )

                            target.write(chunk)

                if actual_file_size != entry.file_size:
                    raise HTTPException(
                        status_code=400,
                        detail="ZIP contains a file with an invalid size."
                    )

                extracted_file_count += 1

        # Save repository metadata
        metadata_dir = STORAGE_DIR / "repository_metadata"
        metadata_dir.mkdir(parents=True, exist_ok=True)

        metadata = {
            "repository_id": repository_id,
            "repository_name": Path(file.filename).stem,
            "original_filename": Path(file.filename).name,
            "file_count": extracted_file_count,
            "extracted_bytes": extracted_bytes,
            "status": "uploaded"
        }

        metadata_path = metadata_dir / f"{repository_id}.json"

        metadata_path.write_text(
            json.dumps(metadata, indent=4),
            encoding="utf-8"
        )

        return metadata

    except zipfile.BadZipFile:
        raise HTTPException(
            status_code=400,
            detail="The ZIP archive is damaged or invalid."
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Repository upload failed: {str(error)}"
        )

    finally:
        # Remove temporary ZIP file
        if temp_zip_path and temp_zip_path.exists():
            temp_zip_path.unlink()

        # Remove partially extracted repository if upload failed
        if repository_path and repository_path.exists():
            metadata_path = (
                STORAGE_DIR
                / "repository_metadata"
                / f"{repository_path.name}.json"
            )

            if not metadata_path.exists():
                shutil.rmtree(repository_path, ignore_errors=True)

        await file.close()
