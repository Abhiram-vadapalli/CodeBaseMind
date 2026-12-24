
export function getNodeNeighborhood(graph, nodeId) {

  const nodes = graph?.nodes || []

  const edges = graph?.edges || []


  if (!nodeId) {
    return graph
  }


  const exists = nodes.some(
    node => node.id === nodeId
  )

  if (!exists) {
    return graph
  }


  const neighborIds = new Set([nodeId])


  // Include immediate incoming and outgoing neighbors.

  for (const edge of edges) {

    if (edge.source === nodeId) {
      neighborIds.add(edge.target)
    }

    if (edge.target === nodeId) {
      neighborIds.add(edge.source)
    }

  }


  const neighborhoodNodes = nodes.filter(
    node => neighborIds.has(node.id)
  )


  // Preserve relationships between visible neighbors.

  const neighborhoodEdges = edges.filter(
    edge =>
      neighborIds.has(edge.source) &&
      neighborIds.has(edge.target)
  )


  return {

    ...graph,

    nodes: neighborhoodNodes,

    edges: neighborhoodEdges,

    total_nodes: neighborhoodNodes.length,

    total_edges: neighborhoodEdges.length,

  }

}
