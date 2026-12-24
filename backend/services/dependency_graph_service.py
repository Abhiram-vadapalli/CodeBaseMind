import json
import re
from backend.config import STORAGE_DIR


def get_saved_dependency_graph(repository_id: str) -> dict:

    if not re.fullmatch(r"repo_[a-zA-Z0-9]+", repository_id):
        raise ValueError("Invalid repository ID.")

    graph_file = (
        STORAGE_DIR
        / "dependency_graphs"
        / f"{repository_id}.json"
    )

    if not graph_file.exists():
        raise FileNotFoundError(
            "Dependency graph not found. Run dependency analysis first."
        )

    with open(graph_file, "r", encoding="utf-8") as file:
        graph_data = json.load(file)

    return {
        "repository_id": repository_id,
        "total_nodes": len(graph_data.get("nodes", [])),
        "total_edges": len(graph_data.get("edges", [])),
        "nodes": graph_data.get("nodes", []),
        "edges": graph_data.get("edges", [])
    }