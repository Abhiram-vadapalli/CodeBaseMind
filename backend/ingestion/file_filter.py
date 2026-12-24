
from pathlib import Path


# Source-code and useful project files
ALLOWED_EXTENSIONS = {
    ".py", ".pyw",
    ".js", ".jsx",
    ".ts", ".tsx",
    ".java",
    ".c", ".cpp", ".h", ".hpp",
    ".cs",
    ".go",
    ".rs",
    ".php",
    ".rb",
    ".swift",
    ".kt",
    ".html", ".css", ".scss",
    ".json", ".yaml", ".yml",
    ".toml", ".ini",
    ".md", ".txt",
    ".sql",
    ".sh",
    ".bat", ".ps1",
    ".xml",
    ".dockerfile",
    ".ipynb",
".csv"
}

IGNORED_DIRECTORIES = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".next",
    "dist",
    "build",
    "coverage",
}

IGNORED_FILES = {
    ".env",
    "id_rsa",
    "id_ed25519",
}

MAX_FILE_SIZE = 1 * 1024 * 1024  # 1 MB per file


def is_ignored_directory(directory_name: str) -> bool:
    return directory_name.lower() in IGNORED_DIRECTORIES


def is_ignored_file(filename: str) -> bool:
    name = filename.lower()

    if name in IGNORED_FILES:
        return True

    # Ignore environment files except the example template
    if name.startswith(".env.") and name != ".env.example":
        return True

    # Ignore common private-key and certificate files
    if Path(name).suffix in {".pem", ".key", ".p12", ".pfx"}:
        return True

    return False


def is_supported_file(file_path: Path) -> bool:
    if is_ignored_file(file_path.name):
        return False

    return file_path.suffix.lower() in ALLOWED_EXTENSIONS


def is_file_size_valid(file_path: Path) -> bool:
    try:
        return file_path.stat().st_size <= MAX_FILE_SIZE
    except OSError:
        return False


def get_language(file_path: Path) -> str:
    extension = file_path.suffix.lower()

    language_map = {
        ".py": "Python",
        ".pyw": "Python",
        ".js": "JavaScript",
        ".jsx": "JavaScript",
        ".ts": "TypeScript",
        ".tsx": "TypeScript",
        ".java": "Java",
        ".c": "C",
        ".cpp": "C++",
        ".h": "C/C++",
        ".hpp": "C++",
        ".cs": "C#",
        ".go": "Go",
        ".rs": "Rust",
        ".php": "PHP",
        ".rb": "Ruby",
        ".swift": "Swift",
        ".kt": "Kotlin",
        ".html": "HTML",
        ".css": "CSS",
        ".scss": "SCSS",
        ".json": "JSON",
        ".yaml": "YAML",
        ".yml": "YAML",
        ".toml": "TOML",
        ".ini": "INI",
        ".md": "Markdown",
        ".txt": "Text",
        ".sql": "SQL",
        ".sh": "Shell",
        ".bat": "Batch",
        ".ps1": "PowerShell",
        ".xml": "XML",
    }

    if file_path.name.lower() == "dockerfile":
        return "Dockerfile"

    return language_map.get(extension, "Unknown")
