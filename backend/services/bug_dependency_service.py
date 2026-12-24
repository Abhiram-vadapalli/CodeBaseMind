from backend.services.bug_retrieval_service import (
    retrieve_bug_context
)

from backend.services.dependency_graph_service import (
    get_saved_dependency_graph
)


def investigate_bug_dependencies(
    repository_id: str,
    error_text: str
) -> dict:

    # Step 1: Retrieve relevant repository code
    bug_context = retrieve_bug_context(
        repository_id,
        error_text
    )

    # Step 2: Identify unique relevant files
    relevant_files = sorted({
        chunk["file_path"]
        for chunk in bug_context.get("relevant_code", [])
        if chunk.get("file_path")
        and chunk["file_path"] != "Unknown"
    })

    # Step 3: Load the saved dependency graph
    try:

        graph_data = get_saved_dependency_graph(
            repository_id
        )

        graph_available = True

    except FileNotFoundError:

        graph_data = {
            "nodes": [],
            "edges": []
        }

        graph_available = False

    # Step 4: Identify relevant graph nodes
    relevant_nodes = set(relevant_files)

    for node in graph_data.get("nodes", []):

        if node.get("file_path") in relevant_files:

            relevant_nodes.add(node["id"])

    # Step 5: Find connected dependencies
    related_dependencies = []
    connected_nodes = set()

    for edge in graph_data.get("edges", []):

        source = edge.get("source")
        target = edge.get("target")

        relationship = edge.get("relationship")

        if relationship not in ["imports", "calls"]:
            continue

        if source in relevant_nodes or target in relevant_nodes:

            related_dependencies.append(edge)

            if source:
                connected_nodes.add(source)

            if target:
                connected_nodes.add(target)

    # Remove already identified relevant nodes
    connected_nodes.difference_update(relevant_nodes)

    # Step 6: Return combined investigation context
    return {
        **bug_context,

        "analysis_type": "Bug Dependency Investigation",

        "dependency_graph_available": graph_available,

        "total_relevant_files": len(relevant_files),

        "relevant_files": relevant_files,

        "total_related_dependencies": len(
            related_dependencies
        ),

        "related_dependencies": related_dependencies,

        "connected_nodes": sorted(connected_nodes)
    }