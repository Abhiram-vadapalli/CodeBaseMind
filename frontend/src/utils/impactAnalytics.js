
const DEPENDENCY_RELATIONSHIPS = new Set([
  'imports',
  'calls',
])


export function getImpactNodeDetails(nodeId, nodeMap) {

  const node = nodeMap.get(nodeId)

  return {

    id: nodeId,

    name:
      node?.name ||
      nodeId.split('/').pop(),

    nodeType:
      node?.node_type || 'unknown',

    filePath:
      node?.file_path ||
      (node?.node_type === 'file' ? nodeId : null),

    line:
      node?.line ?? null,

  }

}


// ----------------------------------------
// Reconstruct shortest dependency paths
// ----------------------------------------

export function buildImpactPaths(graph, targetNode) {

  const nodes = graph?.nodes || []

  const edges = graph?.edges || []


  const nodeIds = new Set(
    nodes.map(node => node.id)
  )


  if (!nodeIds.has(targetNode)) {

    return new Map()

  }


  const reverseAdjacency = new Map()


  for (const edge of edges) {

    if (
      !DEPENDENCY_RELATIONSHIPS.has(edge.relationship)
    ) {
      continue
    }


    if (
      !nodeIds.has(edge.source) ||
      !nodeIds.has(edge.target)
    ) {
      continue
    }


    if (!reverseAdjacency.has(edge.target)) {

      reverseAdjacency.set(edge.target, [])

    }


    reverseAdjacency.get(edge.target).push({

      nodeId: edge.source,

      relationship: edge.relationship,

    })

  }


  const paths = new Map()

  paths.set(targetNode, {

    nodeIds: [targetNode],

    relationships: [],

    distance: 0,

  })


  const queue = [targetNode]

  let cursor = 0


  while (cursor < queue.length) {

    const current = queue[cursor++]

    const currentPath = paths.get(current)


    const neighbors =
      reverseAdjacency.get(current) || []


    for (const neighbor of neighbors) {

      if (paths.has(neighbor.nodeId)) {
        continue
      }


      paths.set(neighbor.nodeId, {

        nodeIds: [

          ...currentPath.nodeIds,

          neighbor.nodeId,

        ],

        relationships: [

          ...currentPath.relationships,

          neighbor.relationship,

        ],

        distance: currentPath.distance + 1,

      })


      queue.push(neighbor.nodeId)

    }

  }


  return paths

}


// ----------------------------------------
// Normalize backend impact results
// ----------------------------------------

export function calculateImpactAnalytics(result, graph) {

  if (!result) return null


  const targetNode = result.target_node


  const nodeMap = new Map(

    (graph?.nodes || []).map(node => [

      node.id,

      node,

    ])

  )


  const directIds = [

    ...new Set(result.direct_impact),

  ].filter(id => id !== targetNode)


  const directSet = new Set(directIds)


  const indirectIds = [

    ...new Set(result.indirect_impact),

  ].filter(id =>

    id !== targetNode && !directSet.has(id)

  )


  const paths = buildImpactPaths(

    graph,

    targetNode

  )


  const directComponents = directIds.map(id => ({

    ...getImpactNodeDetails(id, nodeMap),

    impactType: 'direct',

    path: paths.get(id) || null,

  }))


  const indirectComponents = indirectIds.map(id => ({

    ...getImpactNodeDetails(id, nodeMap),

    impactType: 'indirect',

    path: paths.get(id) || null,

  }))


  const components = [

    ...directComponents,

    ...indirectComponents,

  ]


  const affectedFiles = components.filter(

    item => item.nodeType === 'file'

  )


  const affectedFunctions = components.filter(

    item => item.nodeType === 'function'

  )


  const unknownComponents = components.filter(

    item => !['file', 'function'].includes(
      item.nodeType
    )

  )


  const uniqueFilePaths = new Set(

    components

      .map(item => item.filePath)

      .filter(Boolean)

  )


  const validPaths = components.filter(item => {

    if (!item.path) return false

    return item.impactType === 'direct'

      ? item.path.distance === 1

      : item.path.distance > 1

  })


  const maxDepth = validPaths.reduce(

    (maximum, item) => Math.max(

      maximum,

      item.path.distance

    ),

    0

  )


  const graphConsistent =

    nodeMap.has(targetNode) &&

    paths.size - 1 === components.length &&

    validPaths.length === components.length


  const totalGraphNodes = nodeMap.size


  const impactCoverage =

    graphConsistent && totalGraphNodes > 1

      ? Number(

          (
            components.length /
            (totalGraphNodes - 1) * 100
          ).toFixed(1)

        )

      : null


  return {

    target: getImpactNodeDetails(
      targetNode,
      nodeMap
    ),

    directComponents,

    indirectComponents,

    components,

    affectedFiles,

    affectedFunctions,

    unknownComponents,

    totalDirect: directComponents.length,

    totalIndirect: indirectComponents.length,

    totalAffected: components.length,

    totalAffectedFiles: affectedFiles.length,

    totalAffectedFunctions: affectedFunctions.length,

    totalUniqueFilePaths: uniqueFilePaths.size,

    totalGraphNodes,

    impactCoverage,

    maxDepth,

    validPaths,

    graphConsistent,

  }

}
