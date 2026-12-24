import networkx as nx


def analyze_change_impact(
    graph: nx.DiGraph,
    target_node: str
) -> dict:

    if target_node not in graph:
        raise ValueError(
            f"Target '{target_node}' not found in dependency graph."
        )

    # Create a graph containing only dependency relationships
    dependency_graph = nx.DiGraph()

    dependency_graph.add_nodes_from(
        graph.nodes(data=True)
    )

    for source, target, data in graph.edges(data=True):

        if data.get("relationship") in ["imports", "calls"]:

            dependency_graph.add_edge(
                source,
                target,
                **data
            )

    # Reverse the dependency direction
    reverse_graph = dependency_graph.reverse(copy=False)

    # Find affected nodes and their distances
    distances = nx.single_source_shortest_path_length(
        reverse_graph,
        target_node
    )

    direct_impact = []
    indirect_impact = []

    for node, distance in distances.items():

        if node == target_node:
            continue

        if distance == 1:
            direct_impact.append(node)

        elif distance > 1:
            indirect_impact.append(node)

    return {
        "target_node": target_node,
        "direct_impact": sorted(direct_impact),
        "indirect_impact": sorted(indirect_impact),
        "total_direct_impact": len(direct_impact),
        "total_indirect_impact": len(indirect_impact),
        "total_affected_nodes": (
            len(direct_impact) + len(indirect_impact)
        )
    }