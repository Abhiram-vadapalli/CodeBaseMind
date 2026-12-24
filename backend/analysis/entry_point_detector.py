
import ast
import json

from pathlib import Path, PurePosixPath
from collections import Counter


MAX_SOURCE_FILE_SIZE = 2 * 1024 * 1024


# ==========================================
# Filename-Based Entry Point Registry
# ==========================================

ENTRY_POINT_FILENAMES = {
    "main.py": ("python_application", 50),
    "__main__.py": ("python_application", 70),
    "app.py": ("python_application", 40),
    "run.py": ("python_application", 40),
    "manage.py": ("django_management", 50),
    "wsgi.py": ("wsgi_application", 50),
    "asgi.py": ("asgi_application", 50),
    "cli.py": ("cli_application", 50),
    "main.jsx": ("frontend_application", 50),
    "main.tsx": ("frontend_application", 50),
    "index.jsx": ("frontend_application", 40),
    "index.tsx": ("frontend_application", 40),
    "app.jsx": ("frontend_component", 30),
    "app.tsx": ("frontend_component", 30),
    "server.js": ("node_application", 50),
    "server.ts": ("node_application", 50),
    "index.js": ("javascript_application", 30),
    "index.ts": ("typescript_application", 30),
    "index.html": ("web_document", 40)
}


STARTUP_SCRIPT_NAMES = {
    "start",
    "dev",
    "serve",
    "preview"
}


# ==========================================
# Create Entry Point Record
# ==========================================

def create_entry_point(
    file_path: str,
    entry_type: str,
    detection_method: str,
    score: int,
    description: str,
    line_number: int | None = None,
    details: dict | None = None
) -> dict:

    return {
        "file_path": file_path,
        "entry_type": entry_type,
        "detection_method": detection_method,
        "score": score,
        "description": description,
        "line_number": line_number,
        "details": details or {}
    }


# ==========================================
# Safely Resolve Repository File
# ==========================================

def resolve_repository_file(
    repository_path: Path,
    file_path: str
) -> Path:

    relative_path = PurePosixPath(file_path)

    if (
        relative_path.is_absolute()
        or ".." in relative_path.parts
        or "\\" in file_path
        or ":" in file_path
        or not relative_path.parts
    ):

        raise ValueError(
            "Invalid repository file path."
        )

    current = repository_path

    for part in relative_path.parts:

        current = current / part

        if current.is_symlink():

            raise ValueError(
                "Symbolic links are not supported."
            )

        if (
            hasattr(current, "is_junction")
            and current.is_junction()
        ):

            raise ValueError(
                "Directory junctions are not supported."
            )

    resolved = current.resolve()

    if not resolved.is_relative_to(
        repository_path
    ):

        raise ValueError(
            "File is outside the repository."
        )

    if not resolved.is_file():

        raise FileNotFoundError(
            "Repository file not found."
        )

    return resolved


# ==========================================
# Read Source File Without Executing It
# ==========================================

def read_source_file(
    file_path: Path
) -> str:

    if file_path.stat().st_size > MAX_SOURCE_FILE_SIZE:

        raise ValueError(
            "Source file exceeds analysis size limit."
        )

    with file_path.open("rb") as file:

        content = file.read(
            MAX_SOURCE_FILE_SIZE + 1
        )

    if len(content) > MAX_SOURCE_FILE_SIZE:

        raise ValueError(
            "Source file exceeds analysis size limit."
        )

    return content.decode("utf-8-sig")


# ==========================================
# Detect Filename-Based Entry Points
# ==========================================

def detect_filename_entry_point(
    file_path: str
) -> list[dict]:

    filename = PurePosixPath(
        file_path
    ).name.casefold()

    if filename not in ENTRY_POINT_FILENAMES:

        return []

    entry_type, score = (
        ENTRY_POINT_FILENAMES[filename]
    )

    return [
        create_entry_point(
            file_path=file_path,
            entry_type=entry_type,
            detection_method="filename",
            score=score,
            description=(
                "Conventional entry point filename."
            )
        )
    ]


# ==========================================
# Identify Python Main Guard
# ==========================================

def is_python_main_guard(
    node: ast.AST
) -> bool:

    if not isinstance(node, ast.If):

        return False

    test = node.test

    if not isinstance(test, ast.Compare):

        return False

    if (
        len(test.ops) != 1
        or len(test.comparators) != 1
        or not isinstance(test.ops[0], ast.Eq)
    ):

        return False

    left = test.left

    right = test.comparators[0]

    def is_name(value):

        return (
            isinstance(value, ast.Name)
            and value.id == "__name__"
        )

    def is_main(value):

        return (
            isinstance(value, ast.Constant)
            and value.value == "__main__"
        )

    return (
        is_name(left) and is_main(right)
    ) or (
        is_main(left) and is_name(right)
    )


# ==========================================
# Extract Python Framework Imports
# ==========================================

def extract_framework_aliases(
    tree: ast.Module
) -> dict:

    aliases = {}

    supported_frameworks = {
        "fastapi": "FastAPI",
        "flask": "Flask"
    }

    for node in tree.body:

        if isinstance(node, ast.ImportFrom):

            if node.level != 0:

                continue

            module = node.module

            if module not in supported_frameworks:

                continue

            for imported in node.names:

                if imported.name == (
                    supported_frameworks[module]
                ):

                    aliases[
                        imported.asname or imported.name
                    ] = module

        elif isinstance(node, ast.Import):

            for imported in node.names:

                if imported.name in supported_frameworks:

                    alias = (
                        imported.asname or imported.name
                    )

                    class_name = (
                        supported_frameworks[
                            imported.name
                        ]
                    )

                    aliases[
                        f"{alias}.{class_name}"
                    ] = imported.name

    return aliases


# ==========================================
# Extract Python Call Name
# ==========================================

def get_call_name(
    node: ast.AST
) -> str | None:

    if isinstance(node, ast.Name):

        return node.id

    if isinstance(node, ast.Attribute):

        parent = get_call_name(node.value)

        if parent:

            return f"{parent}.{node.attr}"

    return None


# ==========================================
# Analyze Python Entry Points
# ==========================================

def detect_python_entry_points(
    file_path: str,
    content: str
) -> list[dict]:

    tree = ast.parse(content)

    entry_points = []

    framework_aliases = (
        extract_framework_aliases(tree)
    )

    # Inspect top-level statements only.

    for node in tree.body:

        if is_python_main_guard(node):

            entry_points.append(
                create_entry_point(
                    file_path=file_path,
                    entry_type="python_main_guard",
                    detection_method="python_ast",
                    score=90,
                    description=(
                        "Top-level Python main guard "
                        "detected."
                    ),
                    line_number=node.lineno
                )
            )

        if not isinstance(
            node,
            (ast.Assign, ast.AnnAssign)
        ):

            continue

        value = node.value

        if not isinstance(value, ast.Call):

            continue

        call_name = get_call_name(
            value.func
        )

        framework = framework_aliases.get(
            call_name
        )

        if not framework:

            continue

        targets = (
            node.targets
            if isinstance(node, ast.Assign)
            else [node.target]
        )

        variable_names = [
            target.id
            for target in targets
            if isinstance(target, ast.Name)
        ]

        if not variable_names:

            continue

        entry_points.append(
            create_entry_point(
                file_path=file_path,
                entry_type=f"{framework}_application",
                detection_method="python_ast",
                score=100,
                description=(
                    f"Top-level {framework} "
                    "application initialization detected."
                ),
                line_number=node.lineno,
                details={
                    "framework": framework,
                    "application_variables": (
                        variable_names
                    )
                }
            )
        )

    return entry_points


# ==========================================
# Analyze Package Startup Scripts
# ==========================================

def detect_package_entry_points(
    file_path: str,
    content: str
) -> list[dict]:

    package = json.loads(content)

    if not isinstance(package, dict):

        raise ValueError(
            "Invalid package.json structure."
        )

    entry_points = []

    scripts = package.get("scripts", {})

    if isinstance(scripts, dict):

        startup_scripts = sorted(
            name
            for name, command in scripts.items()
            if name in STARTUP_SCRIPT_NAMES
            and isinstance(command, str)
            and command.strip()
        )

        if startup_scripts:

            entry_points.append(
                create_entry_point(
                    file_path=file_path,
                    entry_type="package_startup_scripts",
                    detection_method="package_json",
                    score=85,
                    description=(
                        "Package startup scripts declared."
                    ),
                    details={
                        "script_names": startup_scripts
                    }
                )
            )

    main_file = package.get("main")

    if (
        isinstance(main_file, str)
        and main_file.strip()
    ):

        entry_points.append(
            create_entry_point(
                file_path=file_path,
                entry_type="package_module_entry",
                detection_method="package_json",
                score=60,
                description=(
                    "Package declares a main module. "
                    "Target existence is not verified."
                )
            )
        )

    return entry_points


# ==========================================
# Detect Developer Reading Points
# ==========================================

def detect_reading_points(
    file_record: dict
) -> list[dict]:

    file_path = file_record["file_path"]

    filename = file_record[
        "file_name"
    ].casefold()

    category = file_record["category"]

    if category == "notebook":

        return [
            create_entry_point(
                file_path=file_path,
                entry_type="notebook",
                detection_method="file_category",
                score=70,
                description=(
                    "Interactive notebook exploration "
                    "starting point."
                )
            )
        ]

    if (
        category == "documentation"
        and filename.startswith("readme")
    ):

        return [
            create_entry_point(
                file_path=file_path,
                entry_type="documentation",
                detection_method="filename",
                score=100,
                description=(
                    "Recommended starting point for "
                    "understanding the repository."
                )
            )
        ]

    return []


# ==========================================
# Aggregate Entry Point Evidence
# ==========================================

def aggregate_entry_points(
    entry_points: list[dict]
) -> list[dict]:

    grouped = {}

    for entry in entry_points:

        key = (
            entry["file_path"],
            entry["entry_type"]
        )

        if key not in grouped:

            grouped[key] = {
                "file_path": entry["file_path"],
                "entry_type": entry["entry_type"],
                "score": entry["score"],
                "evidence": []
            }

        record = grouped[key]

        record["score"] = max(
            record["score"],
            entry["score"]
        )

        evidence = {
            "detection_method": (
                entry["detection_method"]
            ),
            "description": entry["description"],
            "line_number": entry["line_number"],
            "details": entry["details"]
        }

        if evidence not in record["evidence"]:

            record["evidence"].append(
                evidence
            )

    results = []

    for record in grouped.values():

        record["evidence_count"] = len(
            record["evidence"]
        )

        record["detection_methods"] = sorted({
            evidence["detection_method"]
            for evidence in record["evidence"]
        })

        results.append(record)

    return sorted(
        results,
        key=lambda item: (
            -item["score"],
            item["file_path"],
            item["entry_type"]
        )
    )


# ==========================================
# Unified Entry Point Detection
# ==========================================

def detect_repository_entry_points(
    repository_path: Path,
    structure_profile: dict
) -> dict:

    repository_path = Path(
        repository_path
    ).resolve()

    if not repository_path.is_dir():

        raise FileNotFoundError(
            "Repository directory not found."
        )

    entry_points = []

    reading_points = []

    failed_files = []

    analyzed_source_files = 0

    files = structure_profile.get(
        "files", []
    )

    for record in files:

        file_path = record["file_path"]

        filename = record[
            "file_name"
        ].casefold()

        category = record["category"]

        # Do not treat tests as startup files.

        if category == "test":

            continue

        try:

            resolved_file = (
                resolve_repository_file(
                    repository_path,
                    file_path
                )
            )

            reading_points.extend(
                detect_reading_points(record)
            )

            if category == "source_code":

                entry_points.extend(
                    detect_filename_entry_point(
                        file_path
                    )
                )

            # Python static analysis

            if (
                category == "source_code"
                and resolved_file.suffix.casefold()
                == ".py"
            ):

                content = read_source_file(
                    resolved_file
                )

                entry_points.extend(
                    detect_python_entry_points(
                        file_path,
                        content
                    )
                )

                analyzed_source_files += 1

            # JavaScript package configuration

            elif filename == "package.json":

                content = read_source_file(
                    resolved_file
                )

                entry_points.extend(
                    detect_package_entry_points(
                        file_path,
                        content
                    )
                )

                analyzed_source_files += 1

        except (
            OSError,
            ValueError,
            SyntaxError,
            RuntimeError
        ) as error:

            failed_files.append({
                "file_path": file_path,
                "error_type": type(error).__name__
            })

    entry_points = aggregate_entry_points(
        entry_points
    )

    reading_points = aggregate_entry_points(
        reading_points
    )

    entry_type_counts = Counter(
        entry["entry_type"]
        for entry in entry_points
    )

    warnings = []

    if not entry_points:

        warnings.append(
            "No supported application startup "
            "candidates were detected."
        )

    if failed_files:

        warnings.append(
            "Some repository files could not "
            "be analyzed."
        )

    return {
        "summary": {
            "total_files_considered": len(files),

            "total_content_files_analyzed": (
                analyzed_source_files
            ),

            "total_entry_points": len(
                entry_points
            ),

            "total_entry_point_files": len({
                entry["file_path"]
                for entry in entry_points
            }),

            "total_reading_points": len(
                reading_points
            ),

            "total_failed_files": len(
                failed_files
            )
        },

        "primary_entry_point": (
            entry_points[0]
            if entry_points
            else None
        ),

        "recommended_reading_point": (
            reading_points[0]
            if reading_points
            else None
        ),

        "entry_type_distribution": dict(
            sorted(entry_type_counts.items())
        ),

        "entry_points": entry_points,

        "reading_points": reading_points,

        "failed_files": failed_files,

        "warnings": warnings,

        "limitations": [
            "Entry points are inferred from "
            "static repository evidence.",

            "Scores are prioritization weights, "
            "not probabilities.",

            "Detected applications and scripts "
            "are never executed.",

            "JavaScript entry points are primarily "
            "filename and manifest based.",

            "Application factories and dynamic "
            "initialization may not be detected.",

            "Runtime startup success is not verified."
        ]
    }
