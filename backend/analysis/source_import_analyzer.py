
import ast
import json
import re
import sys

from pathlib import Path

from tree_sitter_language_pack import get_parser

from backend.analysis.technology_registry import (
    identify_technology
)

from backend.analysis.language_detector import (
    detect_notebook_language
)


MAX_SOURCE_FILE_SIZE = 2 * 1024 * 1024
MAX_NOTEBOOK_FILE_SIZE = 20 * 1024 * 1024


SUPPORTED_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".mjs",
    ".cjs",
    ".ts",
    ".tsx",
    ".ipynb"
}


JS_LANGUAGE_MAP = {
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".ts": "typescript",
    ".tsx": "tsx"
}


# ==========================================
# Extract Root Package Name
# ==========================================

def extract_root_package(
    module_name: str,
    ecosystem: str
) -> str:

    if ecosystem == "python":

        return module_name.split(".")[0]

    # Scoped JavaScript packages
    # Example: @angular/core/testing

    if module_name.startswith("@"):

        parts = module_name.split("/")

        return "/".join(parts[:2])

    return module_name.split("/")[0]


# ==========================================
# Create Standardized Import Record
# ==========================================

def create_import_record(
    module_name: str,
    ecosystem: str,
    line_number: int,
    notebook_cell: int | None = None
) -> dict:

    package_name = extract_root_package(
        module_name,
        ecosystem
    )

    technology = identify_technology(
        package_name
    )

    is_standard_library = (
        ecosystem == "python"
        and package_name in sys.stdlib_module_names
    )

    return {
        "module_name": module_name,
        "package_name": package_name,
        "ecosystem": ecosystem,
        "line_number": line_number,
        "notebook_cell": notebook_cell,
        "is_standard_library": is_standard_library,
        "recognized": technology is not None,
        "technology_name": (
            technology["name"]
            if technology else None
        ),
        "category": (
            technology["category"]
            if technology else None
        )
    }


# ==========================================
# Extract Python Imports Using AST
# ==========================================

def extract_python_imports(
    content: str,
    notebook_cell: int | None = None
) -> list[dict]:

    tree = ast.parse(content)

    imports = []

    for node in ast.walk(tree):

        # Example: import pandas as pd

        if isinstance(node, ast.Import):

            for alias in node.names:

                imports.append(
                    create_import_record(
                        module_name=alias.name,
                        ecosystem="python",
                        line_number=node.lineno,
                        notebook_cell=notebook_cell
                    )
                )

        # Example: from sklearn.model_selection
        # import train_test_split

        elif isinstance(node, ast.ImportFrom):

            # Ignore relative internal imports

            if node.level > 0:
                continue

            if not node.module:
                continue

            imports.append(
                create_import_record(
                    module_name=node.module,
                    ecosystem="python",
                    line_number=node.lineno,
                    notebook_cell=notebook_cell
                )
            )

    return sorted(
        imports,
        key=lambda item: item["line_number"]
    )


# ==========================================
# Read JavaScript String Literal
# ==========================================

def read_js_string(
    node,
    source_bytes: bytes
) -> str | None:

    if node is None or node.type != "string":
        return None

    raw = source_bytes[
        node.start_byte:node.end_byte
    ].decode("utf-8", errors="replace")

    if len(raw) < 2:
        return None

    if raw[0] not in {"'", '"'}:
        return None

    if raw[-1] != raw[0]:
        return None

    value = raw[1:-1]

    # Skip escaped or unusual module specifiers

    if "\\" in value:
        return None

    return value


# ==========================================
# Validate JavaScript Package Specifier
# ==========================================

def is_js_package(
    module_name: str
) -> bool:

    if not module_name:
        return False

    if module_name.startswith(
        (".", "/", "#", "node:")
    ):

        return False

    return bool(
        re.fullmatch(
            r"@?[a-zA-Z0-9_][a-zA-Z0-9_./@-]*",
            module_name
        )
    )


# ==========================================
# Extract JavaScript / TypeScript Imports
# ==========================================

def extract_javascript_imports(
    content: str,
    extension: str
) -> list[dict]:

    parser_name = JS_LANGUAGE_MAP.get(
        extension.lower()
    )

    if parser_name is None:
        return []

    parser = get_parser(parser_name)

    source_bytes = content.encode("utf-8")

    tree = parser.parse(source_bytes)

    imports = []

    stack = [tree.root_node]

    while stack:

        node = stack.pop()

        module_name = None

        # Static imports and re-exports

        if node.type in {
            "import_statement",
            "export_statement"
        }:

            source_node = node.child_by_field_name(
                "source"
            )

            module_name = read_js_string(
                source_node,
                source_bytes
            )

        # require("express")
        # import("axios")

        elif node.type == "call_expression":

            function_node = (
                node.child_by_field_name("function")
            )

            arguments_node = (
                node.child_by_field_name("arguments")
            )

            if (
                function_node is not None
                and arguments_node is not None
            ):

                function_name = source_bytes[
                    function_node.start_byte:
                    function_node.end_byte
                ].decode(
                    "utf-8",
                    errors="replace"
                )

                if function_name in {
                    "require", "import"
                }:

                    arguments = (
                        arguments_node.named_children
                    )

                    if arguments:

                        module_name = read_js_string(
                            arguments[0],
                            source_bytes
                        )

        if (
            module_name
            and is_js_package(module_name)
        ):

            imports.append(
                create_import_record(
                    module_name=module_name,
                    ecosystem="javascript",
                    line_number=(
                        node.start_point[0] + 1
                    )
                )
            )

        stack.extend(
            reversed(node.named_children)
        )

    return sorted(
        imports,
        key=lambda item: item["line_number"]
    )


# ==========================================
# Extract Notebook Imports
# ==========================================

def extract_notebook_imports(
    file_path: Path
) -> tuple[list[dict], list[dict]]:

    if detect_notebook_language(file_path) != "Python":

        return [], [{
            "reason": (
                "Notebook language is not Python "
                "or could not be identified."
            )
        }]

    with file_path.open(
        "r",
        encoding="utf-8"
    ) as file:

        notebook = json.load(file)

    imports = []
    skipped_cells = []

    code_cell_number = 0

    for cell in notebook.get("cells", []):

        if not isinstance(cell, dict):
            continue

        if cell.get("cell_type") != "code":
            continue

        code_cell_number += 1

        source = cell.get("source", "")

        if isinstance(source, list):

            if not all(
                isinstance(line, str)
                for line in source
            ):

                skipped_cells.append({
                    "notebook_cell": code_cell_number,
                    "reason": "Invalid cell source"
                })

                continue

            source = "".join(source)

        if not isinstance(source, str):
            continue

        # Skip notebook cells containing cell magics

        if source.lstrip().startswith("%%"):

            skipped_cells.append({
                "notebook_cell": code_cell_number,
                "reason": "Notebook cell magic"
            })

            continue

        # Remove simple line magics and shell commands
        # while preserving line numbers

        cleaned_source = "\n".join(
            ""
            if line.lstrip().startswith(("%", "!"))
            else line
            for line in source.splitlines()
        )

        try:

            cell_imports = extract_python_imports(
                content=cleaned_source,
                notebook_cell=code_cell_number
            )

            imports.extend(cell_imports)

        except (
            SyntaxError,
            ValueError,
            RecursionError
        ):

            skipped_cells.append({
                "notebook_cell": code_cell_number,
                "reason": "Unable to parse Python cell"
            })

    return imports, skipped_cells


# ==========================================
# Analyze Individual Source File
# ==========================================

def analyze_source_file(
    file_path: Path
) -> tuple[list[dict], list[dict]]:

    file_path = Path(file_path)

    extension = file_path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:

        return [], []

    size_limit = (
        MAX_NOTEBOOK_FILE_SIZE
        if extension == ".ipynb"
        else MAX_SOURCE_FILE_SIZE
    )

    if file_path.stat().st_size > size_limit:

        raise ValueError(
            "Source file exceeds size limit."
        )

    if extension == ".ipynb":

        return extract_notebook_imports(
            file_path
        )

    content = file_path.read_text(
        encoding="utf-8-sig"
    )

    if extension == ".py":

        return extract_python_imports(
            content
        ), []

    return extract_javascript_imports(
        content,
        extension
    ), []


# ==========================================
# Analyze Repository Source Imports
# ==========================================

def analyze_repository_imports(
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

    imports = []
    analyzed_files = []
    failed_files = []
    skipped_notebook_cells = []

    seen = set()

    for relative_path in file_paths:

        if Path(relative_path).suffix.lower() not in (
            SUPPORTED_EXTENSIONS
        ):

            continue

        try:

            candidate = (
                repository_path / relative_path
            )

            file_path = candidate.resolve()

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

            source_file = file_path.relative_to(
                repository_path
            ).as_posix()

            records, skipped_cells = (
                analyze_source_file(file_path)
            )

            for record in records:

                record["source_file"] = source_file

                imports.append(record)

            for skipped in skipped_cells:

                skipped["source_file"] = source_file

                skipped_notebook_cells.append(
                    skipped
                )

            analyzed_files.append(source_file)

        except (
            OSError,
            ValueError,
            SyntaxError,
            TypeError,
            AttributeError,
            RuntimeError,
            ImportError
        ) as error:

            failed_files.append({
                "file_path": str(relative_path),
                "error_type": type(error).__name__
            })

    recognized = [
        item for item in imports
        if item["recognized"]
    ]

    standard_library = [
        item for item in imports
        if item["is_standard_library"]
    ]

    unknown = [
        item for item in imports
        if not item["recognized"]
        and not item["is_standard_library"]
    ]

    unique_technologies = sorted({
        item["technology_name"]
        for item in recognized
    })

    unique_unknown_packages = sorted({
        item["package_name"]
        for item in unknown
    })

    return {
        "total_source_files_analyzed": len(
            analyzed_files
        ),
        "total_imports": len(imports),
        "total_recognized_imports": len(recognized),
        "total_standard_library_imports": len(
            standard_library
        ),
        "total_unknown_imports": len(unknown),
        "total_unique_technologies": len(
            unique_technologies
        ),
        "unique_technologies": unique_technologies,
        "unknown_packages": unique_unknown_packages,
        "analyzed_files": analyzed_files,
        "failed_files": failed_files,
        "skipped_notebook_cells": (
            skipped_notebook_cells
        ),
        "imports": imports
    }
