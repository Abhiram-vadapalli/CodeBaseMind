
import json

from pathlib import Path
from collections import Counter

from backend.analysis.technology_registry import (
    identify_language
)


# ==========================================
# Notebook Language Aliases
# ==========================================

NOTEBOOK_LANGUAGE_ALIASES = {
    "python": "Python",
    "python2": "Python",
    "python3": "Python",
    "r": "R",
    "ir": "R",
    "julia": "Julia",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "scala": "Scala",
    "java": "Java",
    "bash": "Shell",
    "sql": "SQL"
}


MAX_NOTEBOOK_SIZE = 20 * 1024 * 1024


# ==========================================
# Detect Notebook Language
# ==========================================

def detect_notebook_language(
    file_path: Path
) -> str | None:

    try:

        if file_path.stat().st_size > MAX_NOTEBOOK_SIZE:
            return None

        with file_path.open(
            "r",
            encoding="utf-8"
        ) as file:

            notebook = json.load(file)

        if not isinstance(notebook, dict):
            return None

        metadata = notebook.get("metadata", {})

        if not isinstance(metadata, dict):
            return None

        language_info = metadata.get(
            "language_info", {}
        )

        kernelspec = metadata.get(
            "kernelspec", {}
        )

        candidates = []

        if isinstance(language_info, dict):

            candidates.append(
                language_info.get("name")
            )

        if isinstance(kernelspec, dict):

            candidates.append(
                kernelspec.get("language")
            )

            candidates.append(
                kernelspec.get("name")
            )

        for candidate in candidates:

            if not isinstance(candidate, str):
                continue

            normalized = candidate.strip().casefold()

            language = NOTEBOOK_LANGUAGE_ALIASES.get(
                normalized
            )

            if language:
                return language

        return None

    except (
        OSError,
        UnicodeError,
        ValueError,
        RecursionError
    ):

        return None


# ==========================================
# Detect Individual File Language
# ==========================================

def detect_file_language(
    file_path: Path
) -> str | None:

    file_path = Path(file_path)

    extension = file_path.suffix.lower()

    if extension == ".ipynb":

        return detect_notebook_language(
            file_path
        )

    return identify_language(extension)


# ==========================================
# Generate Language Distribution
# ==========================================

def analyze_language_distribution(
    repository_path: Path,
    file_paths: list[str]
) -> dict:

    repository_path = Path(
        repository_path
    ).resolve()

    if not repository_path.is_dir():

        raise FileNotFoundError(
            "Repository directory not found."
        )

    language_counts = Counter()

    detected_files = []
    unrecognized_files = []

    seen = set()

    for relative_path in file_paths:

        candidate = (
            repository_path / relative_path
        )

        file_path = candidate.resolve()

        # Prevent access outside repository

        if not file_path.is_relative_to(
            repository_path
        ):

            continue

        if candidate.is_symlink():
            continue

        if not file_path.is_file():
            continue

        if file_path in seen:
            continue

        seen.add(file_path)

        normalized_path = file_path.relative_to(
            repository_path
        ).as_posix()

        language = detect_file_language(
            file_path
        )

        if language is None:

            unrecognized_files.append(
                normalized_path
            )

            continue

        language_counts[language] += 1

        detected_files.append({
            "file_path": normalized_path,
            "language": language,
            "detection_method": (
                "notebook_metadata"
                if file_path.suffix.lower() == ".ipynb"
                else "file_extension"
            )
        })

    total_recognized_files = sum(
        language_counts.values()
    )

    distribution = []

    sorted_languages = sorted(
        language_counts.items(),
        key=lambda item: (-item[1], item[0])
    )

    for language, file_count in sorted_languages:

        percentage = round(
            (
                file_count /
                total_recognized_files
            ) * 100,
            2
        )

        distribution.append({
            "language": language,
            "file_count": file_count,
            "percentage": percentage
        })

    primary_language = (
        distribution[0]["language"]
        if distribution
        else None
    )

    return {
        "total_files_analyzed": len(seen),
        "total_recognized_files": (
            total_recognized_files
        ),
        "total_unrecognized_files": len(
            unrecognized_files
        ),
        "total_languages": len(distribution),
        "primary_language": primary_language,
        "language_distribution": distribution,
        "detected_files": detected_files,
        "unrecognized_files": unrecognized_files
    }
