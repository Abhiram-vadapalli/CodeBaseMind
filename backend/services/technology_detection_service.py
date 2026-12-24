
import json
import os
import re

from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
from tempfile import NamedTemporaryFile

from backend.config import DATA_DIR, STORAGE_DIR

from backend.analysis.language_detector import (
    analyze_language_distribution
)

from backend.analysis.dependency_file_analyzer import (
    analyze_repository_dependencies
)

from backend.analysis.source_import_analyzer import (
    analyze_repository_imports
)

from backend.analysis.development_tool_detector import (
    analyze_repository_tools
)


# ==========================================
# Repository Scanning Configuration
# ==========================================

MAX_REPOSITORY_FILES = 5000

MAX_REPOSITORY_BYTES = 200 * 1024 * 1024

IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".next",
    ".nuxt",
    ".terraform",
    ".ipynb_checkpoints",
    "dist",
    "build",
    "coverage"
}


SENSITIVE_FILENAMES = {
    ".env",
    ".npmrc",
    ".pypirc",
    ".netrc",
    "id_rsa",
    "id_ed25519",
    "credentials.json",
    "secrets.json"
}


SENSITIVE_EXTENSIONS = {
    ".pem",
    ".key",
    ".p12",
    ".pfx"
}


# ==========================================
# Validate Repository ID
# ==========================================

def validate_repository_id(
    repository_id: str
) -> None:

    if not isinstance(repository_id, str):

        raise ValueError(
            "Invalid repository ID."
        )

    if not re.fullmatch(
        r"repo_[a-f0-9]{32}",
        repository_id
    ):

        raise ValueError(
            "Invalid repository ID format."
        )


# ==========================================
# Resolve Repository Directory
# ==========================================

def get_repository_path(
    repository_id: str
) -> Path:

    validate_repository_id(repository_id)

    data_directory = Path(DATA_DIR).resolve()

    candidate = data_directory / repository_id

    if candidate.is_symlink():

        raise ValueError(
            "Repository cannot be a symbolic link."
        )

    repository_path = candidate.resolve()

    if not repository_path.is_relative_to(
        data_directory
    ):

        raise ValueError(
            "Invalid repository directory."
        )

    if not repository_path.is_dir():

        raise FileNotFoundError(
            "Repository directory not found."
        )

    return repository_path


# ==========================================
# Identify Sensitive Files
# ==========================================

def is_sensitive_file(
    file_path: Path
) -> bool:

    filename = file_path.name.casefold()

    if filename in SENSITIVE_FILENAMES:
        return True

    if filename.startswith(".env."):
        return True

    if file_path.suffix.casefold() in (
        SENSITIVE_EXTENSIONS
    ):

        return True

    return False


# ==========================================
# Scan Repository Files
# ==========================================

def scan_repository_files(
    repository_path: Path
) -> dict:

    repository_path = Path(
        repository_path
    ).resolve()

    if not repository_path.is_dir():

        raise FileNotFoundError(
            "Repository directory not found."
        )

    file_paths = []

    total_bytes = 0
    skipped_files = 0
    ignored_directories = 0

    scan_truncated = False

    for root, directories, filenames in os.walk(
        repository_path,
        followlinks=False
    ):

        root_path = Path(root)

        allowed_directories = []

        for directory in sorted(directories):

            directory_path = (
                root_path / directory
            )

            if (
                directory.casefold()
                in IGNORED_DIRECTORIES
                or directory_path.is_symlink()
            ):

                ignored_directories += 1
                continue

            allowed_directories.append(
                directory
            )

        directories[:] = allowed_directories

        for filename in sorted(filenames):

            candidate = root_path / filename

            try:

                if candidate.is_symlink():

                    skipped_files += 1
                    continue

                if is_sensitive_file(candidate):

                    skipped_files += 1
                    continue

                file_path = candidate.resolve()

                if not file_path.is_relative_to(
                    repository_path
                ):

                    skipped_files += 1
                    continue

                if not file_path.is_file():

                    skipped_files += 1
                    continue

                file_size = file_path.stat().st_size

                if (
                    len(file_paths)
                    >= MAX_REPOSITORY_FILES
                    or total_bytes + file_size
                    > MAX_REPOSITORY_BYTES
                ):

                    scan_truncated = True
                    break

                relative_path = (
                    file_path.relative_to(
                        repository_path
                    ).as_posix()
                )

                file_paths.append(relative_path)

                total_bytes += file_size

            except (
                OSError,
                ValueError,
                RuntimeError
            ):

                skipped_files += 1

        if scan_truncated:
            break

    return {
        "file_paths": sorted(file_paths),
        "total_files": len(file_paths),
        "total_bytes": total_bytes,
        "skipped_files": skipped_files,
        "ignored_directories": ignored_directories,
        "scan_truncated": scan_truncated
    }


# ==========================================
# Add Technology Evidence
# ==========================================

def add_technology_evidence(
    technologies: dict,
    name: str,
    category: str,
    evidence: dict
) -> None:

    if not name:
        return

    key = name.casefold()

    if key not in technologies:

        technologies[key] = {
            "name": name,
            "category": category,
            "categories": set(),
            "evidence": [],
            "evidence_keys": set()
        }

    technology = technologies[key]

    technology["categories"].add(category)

    evidence_key = json.dumps(
        evidence,
        sort_keys=True
    )

    if evidence_key not in (
        technology["evidence_keys"]
    ):

        technology["evidence"].append(
            evidence
        )

        technology["evidence_keys"].add(
            evidence_key
        )


# ==========================================
# Aggregate Technology Evidence
# ==========================================

def aggregate_technologies(
    language_result: dict,
    dependency_result: dict,
    import_result: dict,
    tool_result: dict
) -> list[dict]:

    technologies = {}

    # --------------------------------------
    # Programming languages
    # --------------------------------------

    for item in language_result["detected_files"]:

        language = item["language"]

        category = (
            "Web Technology"
            if language in {"HTML", "CSS", "SCSS"}
            else "Programming Language"
        )

        add_technology_evidence(
            technologies=technologies,
            name=language,
            category=category,
            evidence={
                "source_file": item["file_path"],
                "source_type": "language",
                "detection_method": (
                    item["detection_method"]
                )
            }
        )

    # --------------------------------------
    # Declared dependencies
    # --------------------------------------

    for item in dependency_result["dependencies"]:

        if not item["recognized"]:
            continue

        add_technology_evidence(
            technologies=technologies,
            name=item["technology_name"],
            category=item["category"],
            evidence={
                "source_file": item["source_file"],
                "source_type": "dependency",
                "detection_method": (
                    "dependency_manifest"
                ),
                "package_name": item["package_name"],
                "version": item["version"],
                "dependency_type": (
                    item["dependency_type"]
                ),
                "ecosystem": item["ecosystem"]
            }
        )

    # --------------------------------------
    # Source code imports
    # --------------------------------------

    for item in import_result["imports"]:

        if not item["recognized"]:
            continue

        add_technology_evidence(
            technologies=technologies,
            name=item["technology_name"],
            category=item["category"],
            evidence={
                "source_file": item["source_file"],
                "source_type": "source_import",
                "detection_method": (
                    "static_import_analysis"
                ),
                "module_name": item["module_name"],
                "line_number": item["line_number"],
                "notebook_cell": item["notebook_cell"]
            }
        )

    # --------------------------------------
    # Development tools
    # --------------------------------------

    for tool in tool_result["tools"]:

        for item in tool["evidence"]:

            add_technology_evidence(
                technologies=technologies,
                name=tool["name"],
                category=tool["category"],
                evidence={
                    "source_file": item["source_file"],
                    "source_type": "configuration",
                    "detection_method": (
                        item["detection_method"]
                    )
                }
            )

    # --------------------------------------
    # Finalize technology records
    # --------------------------------------

    result = []

    for technology in technologies.values():

        evidence = technology["evidence"]

        source_files = sorted({
            item["source_file"]
            for item in evidence
        })

        source_types = sorted({
            item["source_type"]
            for item in evidence
        })

        detection_methods = sorted({
            item["detection_method"]
            for item in evidence
        })

        evidence_strength = (
            "multiple_source_types"
            if len(source_types) > 1
            else "single_source_type"
        )

        result.append({
            "name": technology["name"],
            "category": technology["category"],
            "categories": sorted(
                technology["categories"]
            ),
            "evidence_count": len(evidence),
            "source_file_count": len(source_files),
            "source_files": source_files,
            "source_types": source_types,
            "detection_methods": detection_methods,
            "evidence_strength": evidence_strength,
            "evidence": evidence
        })

    return sorted(
        result,
        key=lambda item: (
            item["category"].casefold(),
            item["name"].casefold()
        )
    )


# ==========================================
# Collect Unknown Packages
# ==========================================

def collect_unknown_packages(
    dependency_result: dict,
    import_result: dict
) -> list[dict]:

    packages = {}

    for item in dependency_result["dependencies"]:

        if item["recognized"]:
            continue

        key = (
            item["ecosystem"],
            item["normalized_name"]
        )

        if key not in packages:

            packages[key] = {
                "package_name": item["package_name"],
                "ecosystem": item["ecosystem"],
                "source_types": set(),
                "source_files": set()
            }

        packages[key]["source_types"].add(
            "dependency"
        )

        packages[key]["source_files"].add(
            item["source_file"]
        )

    for item in import_result["imports"]:

        if (
            item["recognized"]
            or item["is_standard_library"]
        ):

            continue

        key = (
            item["ecosystem"],
            item["package_name"].casefold()
        )

        if key not in packages:

            packages[key] = {
                "package_name": item["package_name"],
                "ecosystem": item["ecosystem"],
                "source_types": set(),
                "source_files": set()
            }

        packages[key]["source_types"].add(
            "source_import"
        )

        packages[key]["source_files"].add(
            item["source_file"]
        )

    result = []

    for item in packages.values():

        result.append({
            "package_name": item["package_name"],
            "ecosystem": item["ecosystem"],
            "source_types": sorted(
                item["source_types"]
            ),
            "source_files": sorted(
                item["source_files"]
            )
        })

    return sorted(
        result,
        key=lambda item: (
            item["ecosystem"],
            item["package_name"].casefold()
        )
    )


# ==========================================
# Save Technology Profile
# ==========================================

def save_technology_profile(
    repository_id: str,
    profile: dict
) -> Path:

    validate_repository_id(repository_id)

    storage_directory = (
        Path(STORAGE_DIR) / "technology_profiles"
    )

    storage_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = (
        storage_directory / f"{repository_id}.json"
    )

    temporary_path = None

    try:

        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=storage_directory,
            suffix=".tmp",
            delete=False
        ) as file:

            temporary_path = Path(file.name)

            json.dump(
                profile,
                file,
                indent=4,
                ensure_ascii=False
            )

        os.replace(
            temporary_path,
            output_path
        )

    finally:

        if temporary_path is not None:

            temporary_path.unlink(
                missing_ok=True
            )

    return output_path


# ==========================================
# Generate Unified Technology Profile
# ==========================================

def detect_repository_technologies(
    repository_id: str
) -> dict:

    repository_path = get_repository_path(
        repository_id
    )

    scan_result = scan_repository_files(
        repository_path
    )

    file_paths = scan_result["file_paths"]

    # Execute individual detection engines

    language_result = analyze_language_distribution(
        repository_path,
        file_paths
    )

    dependency_result = analyze_repository_dependencies(
        repository_path,
        file_paths
    )

    import_result = analyze_repository_imports(
        repository_path,
        file_paths
    )

    tool_result = analyze_repository_tools(
        repository_path,
        file_paths
    )

    # Aggregate technology evidence

    technologies = aggregate_technologies(
        language_result=language_result,
        dependency_result=dependency_result,
        import_result=import_result,
        tool_result=tool_result
    )

    unknown_packages = collect_unknown_packages(
        dependency_result,
        import_result
    )

    category_counts = Counter(
        item["category"]
        for item in technologies
    )

    grouped_technologies = {}

    for technology in technologies:

        category = technology["category"]

        grouped_technologies.setdefault(
            category,
            []
        ).append(technology["name"])

    # --------------------------------------
    # Analysis warnings
    # --------------------------------------

    warnings = []

    if scan_result["scan_truncated"]:

        warnings.append(
            "Repository scanning reached a size "
            "or file-count limit."
        )

    if dependency_result["failed_files"]:

        warnings.append(
            "Some dependency files could not "
            "be analyzed."
        )

    if import_result["failed_files"]:

        warnings.append(
            "Some source files could not "
            "be analyzed."
        )

    if import_result["skipped_notebook_cells"]:

        warnings.append(
            "Some notebook content was skipped."
        )

    if tool_result["skipped_files"]:

        warnings.append(
            "Some configuration paths could not "
            "be analyzed."
        )

    if not file_paths:

        warnings.append(
            "No eligible repository files found."
        )

    # --------------------------------------
    # Final repository technology profile
    # --------------------------------------

    profile = {
        "repository_id": repository_id,

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "status": (
            "partial"
            if warnings
            else "completed"
        ),

        "summary": {
            "total_files_scanned": (
                scan_result["total_files"]
            ),

            "total_bytes_scanned": (
                scan_result["total_bytes"]
            ),

            "total_languages": (
                language_result["total_languages"]
            ),

            "primary_language": (
                language_result["primary_language"]
            ),

            "total_dependency_files": (
                dependency_result[
                    "total_dependency_files"
                ]
            ),

            "total_source_files_analyzed": (
                import_result[
                    "total_source_files_analyzed"
                ]
            ),

            "total_imports": (
                import_result["total_imports"]
            ),

            "total_development_tools": (
                tool_result["total_tools_detected"]
            ),

            "total_unique_technologies": len(
                technologies
            ),

            "total_technology_categories": len(
                category_counts
            ),

            "total_unknown_packages": len(
                unknown_packages
            )
        },

        "language_distribution": (
            language_result[
                "language_distribution"
            ]
        ),

        "category_distribution": dict(
            sorted(category_counts.items())
        ),

        "technology_stack": dict(
            sorted(grouped_technologies.items())
        ),

        "technologies": technologies,

        "unknown_packages": unknown_packages,

        "analysis_details": {
            "scan": scan_result,
            "languages": language_result,
            "dependencies": dependency_result,
            "imports": import_result,
            "development_tools": tool_result
        },

        "warnings": warnings
    }

    save_technology_profile(
        repository_id,
        profile
    )

    return profile


# ==========================================
# Load Existing Technology Profile
# ==========================================

def get_repository_technology_profile(
    repository_id: str
) -> dict:

    validate_repository_id(repository_id)

    profile_path = (
        Path(STORAGE_DIR)
        / "technology_profiles"
        / f"{repository_id}.json"
    )

    if not profile_path.is_file():

        raise FileNotFoundError(
            "Technology profile not found. "
            "Run technology detection first."
        )

    with profile_path.open(
        "r",
        encoding="utf-8"
    ) as file:

        profile = json.load(file)

    if (
        not isinstance(profile, dict)
        or profile.get("repository_id")
        != repository_id
    ):

        raise ValueError(
            "Invalid technology profile."
        )

    return profile
