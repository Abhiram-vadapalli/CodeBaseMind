
from pathlib import Path
from collections import Counter
from fnmatch import fnmatchcase

from backend.analysis.technology_registry import (
    CONFIGURATION_FILES
)


# ==========================================
# Additional Configuration Files
# ==========================================

ADDITIONAL_CONFIG_FILES = {

    "render.yaml": (
        "Render", "Deployment"
    ),

    "render.yml": (
        "Render", "Deployment"
    ),

    "vercel.json": (
        "Vercel", "Deployment"
    ),

    "netlify.toml": (
        "Netlify", "Deployment"
    ),

    "fly.toml": (
        "Fly.io", "Deployment"
    ),

    "railway.json": (
        "Railway", "Deployment"
    ),

    "railway.toml": (
        "Railway", "Deployment"
    ),

    ".eslintrc": (
        "ESLint", "Code Quality"
    ),

    ".prettierrc": (
        "Prettier", "Code Formatting"
    ),

    ".pre-commit-config.yaml": (
        "pre-commit", "Code Quality"
    ),

    "tox.ini": (
        "Tox", "Testing"
    ),

    "makefile": (
        "Make", "Build Tools"
    ),

    "ruff.toml": (
        "Ruff", "Code Quality"
    ),

    ".ruff.toml": (
        "Ruff", "Code Quality"
    ),

    "tsconfig.json": (
        "TypeScript", "Language Tooling"
    ),

    "azure-pipelines.yml": (
        "Azure Pipelines", "CI/CD"
    ),

    "azure-pipelines.yaml": (
        "Azure Pipelines", "CI/CD"
    )
}


# ==========================================
# Configuration Filename Patterns
# ==========================================

CONFIGURATION_PATTERNS = [

    ("dockerfile.*", "Docker",
     "Containerization"),

    ("*.dockerfile", "Docker",
     "Containerization"),

    ("docker-compose.*.yml", "Docker Compose",
     "Container Orchestration"),

    ("docker-compose.*.yaml", "Docker Compose",
     "Container Orchestration"),

    ("compose.*.yml", "Docker Compose",
     "Container Orchestration"),

    ("compose.*.yaml", "Docker Compose",
     "Container Orchestration"),

    ("*.tf", "Terraform",
     "Infrastructure as Code"),

    ("*.tf.json", "Terraform",
     "Infrastructure as Code"),

    ("vite.config.*", "Vite",
     "Build Tools"),

    ("webpack.config.*", "Webpack",
     "Build Tools"),

    ("tailwind.config.*", "Tailwind CSS",
     "Frontend Styling"),

    ("eslint.config.*", "ESLint",
     "Code Quality"),

    (".eslintrc.*", "ESLint",
     "Code Quality"),

    ("prettier.config.*", "Prettier",
     "Code Formatting"),

    (".prettierrc.*", "Prettier",
     "Code Formatting"),

    ("jest.config.*", "Jest",
     "Testing"),

    ("vitest.config.*", "Vitest",
     "Testing"),

    ("playwright.config.*", "Playwright",
     "Testing"),

    ("cypress.config.*", "Cypress",
     "Testing"),

    ("next.config.*", "Next.js",
     "Frontend Framework")
]


# ==========================================
# Create Tool Detection Record
# ==========================================

def create_tool_record(
    name: str,
    category: str,
    detection_method: str
) -> dict:

    return {
        "name": name,
        "category": category,
        "detection_method": detection_method
    }


# ==========================================
# Detect Tool From Configuration Path
# ==========================================

def detect_tool_from_path(
    file_path: str
) -> list[dict]:

    normalized_path = (
        file_path.replace("\\", "/").lower()
    )

    path = Path(normalized_path)

    filename = path.name

    parts = normalized_path.split("/")

    detected = []

    # Exact filename matching from registry

    if filename in CONFIGURATION_FILES:

        technology = CONFIGURATION_FILES[
            filename
        ]

        detected.append(
            create_tool_record(
                name=technology["name"],
                category=technology["category"],
                detection_method="configuration_file"
            )
        )

    # Additional configuration files

    if filename in ADDITIONAL_CONFIG_FILES:

        name, category = (
            ADDITIONAL_CONFIG_FILES[filename]
        )

        detected.append(
            create_tool_record(
                name=name,
                category=category,
                detection_method="configuration_file"
            )
        )

    # Filename pattern matching

    for pattern, name, category in (
        CONFIGURATION_PATTERNS
    ):

        if fnmatchcase(filename, pattern):

            detected.append(
                create_tool_record(
                    name=name,
                    category=category,
                    detection_method="filename_pattern"
                )
            )

    # GitHub Actions workflow detection

    if path.suffix in {".yml", ".yaml"}:

        for index in range(len(parts) - 2):

            if parts[index:index + 2] == [
                ".github", "workflows"
            ] and index + 3 == len(parts):

                detected.append(
                    create_tool_record(
                        name="GitHub Actions",
                        category="CI/CD",
                        detection_method="directory_pattern"
                    )
                )

                break

    # CircleCI configuration detection

    if (
        filename in {"config.yml", "config.yaml"}
        and len(parts) >= 2
        and parts[-2] == ".circleci"
    ):

        detected.append(
            create_tool_record(
                name="CircleCI",
                category="CI/CD",
                detection_method="directory_pattern"
            )
        )

    # VS Code development container

    if (
        filename == "devcontainer.json"
        and ".devcontainer" in parts[:-1]
    ):

        detected.append(
            create_tool_record(
                name="Dev Containers",
                category="Development Environment",
                detection_method="directory_pattern"
            )
        )

    # Deduplicate technologies for this file

    unique_tools = {}

    for tool in detected:

        unique_tools.setdefault(
            tool["name"],
            tool
        )

    return list(unique_tools.values())


# ==========================================
# Analyze Repository Development Tools
# ==========================================

def analyze_repository_tools(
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

    tools = {}

    matched_files = set()
    seen_files = set()

    skipped_files = []

    for relative_path in file_paths:

        try:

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

            if file_path in seen_files:
                continue

            seen_files.add(file_path)

            source_file = file_path.relative_to(
                repository_path
            ).as_posix()

            detected_tools = detect_tool_from_path(
                source_file
            )

            if not detected_tools:
                continue

            matched_files.add(source_file)

            for tool in detected_tools:

                name = tool["name"]

                if name not in tools:

                    tools[name] = {
                        "name": name,
                        "category": tool["category"],
                        "evidence": []
                    }

                tools[name]["evidence"].append({
                    "source_file": source_file,
                    "detection_method": (
                        tool["detection_method"]
                    )
                })

        except (
            OSError,
            ValueError,
            RuntimeError
        ) as error:

            skipped_files.append({
                "file_path": str(relative_path),
                "error_type": type(error).__name__
            })

    detected_tools = sorted(
        tools.values(),
        key=lambda item: item["name"].casefold()
    )

    category_counts = Counter(
        tool["category"]
        for tool in detected_tools
    )

    for tool in detected_tools:

        tool["evidence_count"] = len(
            tool["evidence"]
        )

    return {
        "total_files_analyzed": len(seen_files),
        "total_configuration_files": len(
            matched_files
        ),
        "total_tools_detected": len(
            detected_tools
        ),
        "total_categories": len(
            category_counts
        ),
        "category_distribution": dict(
            sorted(category_counts.items())
        ),
        "configuration_files": sorted(
            matched_files
        ),
        "skipped_files": skipped_files,
        "tools": detected_tools
    }
