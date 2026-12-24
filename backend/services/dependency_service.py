
import json
import re

from backend.config import DATA_DIR, STORAGE_DIR

from backend.analysis.dependency_extractor import (
    extract_python_dependencies
)

from backend.analysis.dependency_graph import (
    build_dependency_graph,
    get_dependency_summary
)


def read_notebook_code(file_path):
    """Extract Python code cells from a notebook."""

    with open(file_path, "r", encoding="utf-8") as file:
        notebook = json.load(file)

    code_cells = []

    for cell in notebook.get("cells", []):

        if cell.get("cell_type") == "code":

            source = cell.get("source", [])

            if isinstance(source, list):
                code_cells.append("".join(source))
            else:
                code_cells.append(source)

    return "\n\n".join(code_cells)


def analyze_repository_dependencies(repository_id: str) -> dict:
    """
    Analyze Python files and Jupyter notebooks
    and save their dependency graph.
    """

    # Step 1: Validate repository ID
    if not re.fullmatch(r"repo_[a-f0-9]{32}", repository_id):
        raise ValueError("Invalid repository ID.")

    # Step 2: Validate repository path
    data_root = DATA_DIR.resolve()

    repository_path = (
        data_root / repository_id
    ).resolve()

    if not repository_path.is_relative_to(data_root):
        raise ValueError("Invalid repository path.")

    if not repository_path.is_dir():
        raise FileNotFoundError("Repository not found.")

    extracted_files = []
    skipped_files = []

    supported_extensions = {".py", ".ipynb"}

    # Step 3: Read repository files
    for file_path in repository_path.rglob("*"):

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in supported_extensions:
            continue

        relative_path = file_path.relative_to(
            repository_path
        ).as_posix()

        try:

            if file_path.suffix.lower() == ".ipynb":
                content = read_notebook_code(file_path)

            else:
                content = file_path.read_text(
                    encoding="utf-8",
                    errors="replace"
                )

            result = extract_python_dependencies(
                file_path=relative_path,
                content=content
            )

            if result.get("error") is None:
                extracted_files.append(result)

            else:
                skipped_files.append({
                    "file_path": relative_path,
                    "reason": result["error"]
                })

        except (OSError, json.JSONDecodeError) as error:

            skipped_files.append({
                "file_path": relative_path,
                "reason": str(error)
            })

    # Step 4: Build dependency graph
    graph = build_dependency_graph(extracted_files)

    # Step 5: Generate graph summary
    summary = get_dependency_summary(graph)

    # Step 6: Prepare graph storage directory
    graph_directory = STORAGE_DIR / "dependency_graphs"

    graph_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    # Step 7: Convert graph into JSON-compatible data
    graph_data = {
        "nodes": [
            {
                "id": node,
                **attributes
            }
            for node, attributes in graph.nodes(data=True)
        ],

        "edges": [
            {
                "source": source,
                "target": target,
                **attributes
            }
            for source, target, attributes in graph.edges(data=True)
        ]
    }

    # Step 8: Save graph as JSON
    graph_file = graph_directory / f"{repository_id}.json"

    with open(graph_file, "w", encoding="utf-8") as file:
        json.dump(graph_data, file, indent=4)

    # Step 9: Return analysis result
    return {
        "repository_id": repository_id,
        "analysis_type": "Python and Jupyter Notebook dependency analysis",
        **summary,
        "skipped_files": skipped_files,
        "graph_storage": str(graph_file)
    }
