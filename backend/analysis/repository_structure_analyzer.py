
from pathlib import PurePosixPath
from collections import Counter


# ==========================================
# File Classification Registry
# ==========================================

SOURCE_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx",
    ".mjs", ".cjs", ".java", ".cpp", ".c",
    ".cs", ".go", ".rs", ".php", ".rb",
    ".swift", ".kt", ".r", ".sql",
    ".html", ".css", ".scss", ".vue",
    ".svelte", ".sh", ".ps1"
}


DATA_EXTENSIONS = {
    ".csv", ".xlsx", ".xls", ".parquet",
    ".tsv", ".feather", ".sqlite",
    ".sqlite3", ".db", ".arff"
}


DOCUMENTATION_EXTENSIONS = {
    ".md", ".rst", ".pdf", ".docx",
    ".adoc"
}


CONFIGURATION_EXTENSIONS = {
    ".json", ".yaml", ".yml", ".toml",
    ".ini", ".cfg", ".conf", ".xml"
}


ASSET_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".svg",
    ".gif", ".webp", ".ico", ".woff",
    ".woff2", ".ttf", ".mp4", ".mp3"
}


MODEL_EXTENSIONS = {
    ".pkl", ".pickle", ".joblib", ".h5",
    ".keras", ".pt", ".pth", ".onnx",
    ".safetensors"
}


DEPENDENCY_FILENAMES = {
    "requirements.txt",
    "package.json",
    "package-lock.json",
    "pyproject.toml",
    "pipfile",
    "pipfile.lock",
    "poetry.lock",
    "environment.yml",
    "environment.yaml",
    "yarn.lock",
    "pnpm-lock.yaml",
    "go.mod",
    "go.sum",
    "cargo.toml",
    "cargo.lock",
    "pom.xml",
    "build.gradle"
}


# ==========================================
# Normalize Repository File Path
# ==========================================

def normalize_repository_path(
    file_path: str
) -> str | None:

    if not isinstance(file_path, str):
        return None

    normalized = file_path.replace("\\", "/")

    if not normalized or ":" in normalized:
        return None

    path = PurePosixPath(normalized)

    if path.is_absolute():
        return None

    if ".." in path.parts:
        return None

    if not path.parts:
        return None

    return path.as_posix()


# ==========================================
# Classify Repository File
# ==========================================

def classify_repository_file(
    file_path: str
) -> str:

    path = PurePosixPath(file_path)

    filename = path.name.casefold()

    extension = path.suffix.casefold()

    directories = {
        part.casefold()
        for part in path.parts[:-1]
    }

    # Dependency manifests and lockfiles

    if filename in DEPENDENCY_FILENAMES:

        return "dependency"

    if (
        filename.startswith("requirements")
        and extension == ".txt"
    ):

        return "dependency"

    # Documentation

    if filename.startswith(
        ("readme", "license", "changelog")
    ):

        return "documentation"

    # Infrastructure and deployment

    if (
        filename == "dockerfile"
        or filename.startswith("dockerfile.")
        or filename.endswith(".dockerfile")
        or filename.startswith("docker-compose")
        or filename.startswith("compose.")
        or filename == "jenkinsfile"
        or filename == ".gitlab-ci.yml"
        or extension == ".tf"
        or filename.endswith(".tf.json")
        or ".github" in directories
        and "workflows" in directories
    ):

        return "infrastructure"

    # Jupyter notebooks

    if extension == ".ipynb":

        return "notebook"

    # Test source files

    if extension in SOURCE_EXTENSIONS:

        if (
            filename.startswith("test_")
            or filename.endswith("_test.py")
            or ".test." in filename
            or ".spec." in filename
            or directories.intersection({
                "test",
                "tests",
                "__tests__"
            })
        ):

            return "test"

    # Source code

    if extension in SOURCE_EXTENSIONS:

        return "source_code"

    # Datasets

    if extension in DATA_EXTENSIONS:

        return "data"

    # Documentation

    if extension in DOCUMENTATION_EXTENSIONS:

        return "documentation"

    # Configuration

    if extension in CONFIGURATION_EXTENSIONS:

        return "configuration"

    # Static assets

    if extension in ASSET_EXTENSIONS:

        return "asset"

    # Machine learning model artifacts

    if extension in MODEL_EXTENSIONS:

        return "model_artifact"

    return "other"


# ==========================================
# Build Directory Tree
# ==========================================

def build_directory_tree(
    file_paths: list[str]
) -> dict:

    root = {
        "name": "repository",
        "path": "",
        "type": "directory",
        "children": {}
    }

    for file_path in file_paths:

        parts = PurePosixPath(file_path).parts

        current = root

        current_parts = []

        for directory in parts[:-1]:

            current_parts.append(directory)

            directory_path = "/".join(
                current_parts
            )

            if directory not in current["children"]:

                current["children"][directory] = {
                    "name": directory,
                    "path": directory_path,
                    "type": "directory",
                    "children": {}
                }

            current = current["children"][directory]

        filename = parts[-1]

        current["children"][filename] = {
            "name": filename,
            "path": file_path,
            "type": "file",
            "category": classify_repository_file(
                file_path
            )
        }

    return root


# ==========================================
# Convert Tree Into Serializable Structure
# ==========================================

def serialize_directory_tree(
    node: dict
) -> dict:

    if node["type"] == "file":

        return node

    children = sorted(
        node["children"].values(),
        key=lambda item: (
            item["type"] != "directory",
            item["name"].casefold()
        )
    )

    return {
        "name": node["name"],
        "path": node["path"],
        "type": "directory",
        "children": [
            serialize_directory_tree(child)
            for child in children
        ]
    }


# ==========================================
# Analyze Directory Statistics
# ==========================================

def analyze_directory_statistics(
    file_records: list[dict]
) -> list[dict]:

    directories = {}

    for record in file_records:

        path = PurePosixPath(
            record["file_path"]
        )

        parts = path.parts

        for depth in range(1, len(parts)):

            directory_path = "/".join(
                parts[:depth]
            )

            if directory_path not in directories:

                directories[directory_path] = {
                    "directory_name": parts[depth - 1],
                    "directory_path": directory_path,
                    "depth": depth,
                    "total_files": 0,
                    "direct_files": 0,
                    "file_categories": Counter()
                }

            directory = directories[directory_path]

            directory["total_files"] += 1

            directory["file_categories"][
                record["category"]
            ] += 1

            if depth == len(parts) - 1:

                directory["direct_files"] += 1

    results = []

    for directory in directories.values():

        results.append({
            "directory_name": (
                directory["directory_name"]
            ),
            "directory_path": (
                directory["directory_path"]
            ),
            "depth": directory["depth"],
            "total_files": directory["total_files"],
            "direct_files": directory["direct_files"],
            "file_categories": dict(
                sorted(
                    directory["file_categories"].items()
                )
            )
        })

    return sorted(
        results,
        key=lambda item: (
            item["depth"],
            item["directory_path"].casefold()
        )
    )


# ==========================================
# Analyze Complete Repository Structure
# ==========================================

def analyze_repository_structure(
    file_paths: list[str]
) -> dict:

    normalized_paths = set()

    skipped_paths = 0

    for file_path in file_paths:

        normalized = normalize_repository_path(
            file_path
        )

        if normalized is None:

            skipped_paths += 1
            continue

        normalized_paths.add(normalized)

    valid_paths = sorted(normalized_paths)

    file_records = []

    category_counts = Counter()

    extension_counts = Counter()

    root_files = []

    top_level_directories = set()

    maximum_depth = 0

    for file_path in valid_paths:

        path = PurePosixPath(file_path)

        category = classify_repository_file(
            file_path
        )

        extension = (
            path.suffix.casefold()
            or "(no extension)"
        )

        depth = len(path.parts) - 1

        maximum_depth = max(
            maximum_depth,
            depth
        )

        category_counts[category] += 1

        extension_counts[extension] += 1

        if depth == 0:

            root_files.append(file_path)

        else:

            top_level_directories.add(
                path.parts[0]
            )

        file_records.append({
            "file_path": file_path,
            "file_name": path.name,
            "extension": extension,
            "category": category,
            "directory": (
                path.parent.as_posix()
                if depth > 0
                else ""
            ),
            "depth": depth
        })

    directory_statistics = (
        analyze_directory_statistics(
            file_records
        )
    )

    directory_tree = serialize_directory_tree(
        build_directory_tree(valid_paths)
    )

    return {
        "summary": {
            "total_files": len(valid_paths),
            "total_directories": len(
                directory_statistics
            ),
            "total_root_files": len(root_files),
            "total_top_level_directories": len(
                top_level_directories
            ),
            "maximum_directory_depth": maximum_depth,
            "total_file_categories": len(
                category_counts
            ),
            "skipped_paths": skipped_paths
        },

        "root_files": root_files,

        "top_level_directories": sorted(
            top_level_directories
        ),

        "file_category_distribution": dict(
            sorted(category_counts.items())
        ),

        "file_extension_distribution": dict(
            sorted(extension_counts.items())
        ),

        "directory_statistics": directory_statistics,

        "directory_tree": directory_tree,

        "files": file_records
    }
