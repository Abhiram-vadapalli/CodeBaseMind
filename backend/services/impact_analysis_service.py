import networkx as nx

from backend.services.dependency_graph_service import (
    get_saved_dependency_graph
)

from backend.analysis.impact_analyzer import (
    analyze_change_impact
)


def analyze_repository_impact(
    repository_id: str,
    target_node: str
) -> dict:

    # Load the saved dependency graph
    graph_data = get_saved_dependency_graph(
        repository_id
    )

    # Reconstruct the NetworkX graph
    graph = nx.DiGraph()

    # Add nodes
    for node in graph_data.get("nodes", []):

        attributes = node.copy()

        node_id = attributes.pop("id")

        graph.add_node(
            node_id,
            **attributes
        )

    # Add edges
    for edge in graph_data.get("edges", []):

        attributes = edge.copy()

        source = attributes.pop("source")
        target = attributes.pop("target")

        graph.add_edge(
            source,
            target,
            **attributes
        )

    # Perform impact analysis
    result = analyze_change_impact(
        graph,
        target_node
    )

    return {
        "repository_id": repository_id,
        "analysis_type": "Code Change Impact Analysis",
        **result
    }