
const FILE_WIDTH = 250

const FUNCTION_WIDTH = 220

const GROUP_GAP = 90

const NODE_GAP = 120

const FUNCTION_COLUMNS = 3


function getNodeLabel(node) {

  if (node.name) {

    return node.name

  }


  return String(node.id)

    .replace(/\\/g, '/')

    .split('/')

    .pop()

}


function getEdgeColor(relationship) {

  switch (relationship) {

    case 'imports':

      return '#9472f5'

    case 'defines':

      return '#60a5fa'

    case 'calls':

      return '#57d6ad'

    default:

      return '#85859b'

  }

}


// ----------------------------------------
// Convert backend graph to React Flow
// ----------------------------------------

export function createGraphLayout(

  graph,

  {

    showFunctions = true,

    relationships = [
      'imports',
      'defines',
      'calls',
    ],

    search = '',

  } = {}

) {

  const originalNodes = graph?.nodes || []

  const originalEdges = graph?.edges || []


  const query = search.trim().toLowerCase()


  const filteredNodes = originalNodes.filter(
    (node) => {

      if (
        !showFunctions &&
        node.node_type === 'function'
      ) {

        return false

      }


      if (!query) return true


      const searchableText = [

        node.id,

        node.name,

        node.file_path,

        node.node_type,

      ]

        .filter(Boolean)

        .join(' ')

        .toLowerCase()


      return searchableText.includes(query)

    }
  )


  const visibleIds = new Set(

    filteredNodes.map((node) => node.id)

  )


  const filteredEdges = originalEdges.filter(

    (edge) =>

      visibleIds.has(edge.source) &&

      visibleIds.has(edge.target) &&

      relationships.includes(edge.relationship)

  )


  const files = filteredNodes.filter(

    (node) => node.node_type === 'file'

  )


  const functionsByFile = new Map()


  for (const node of filteredNodes) {

    if (node.node_type !== 'function') {

      continue

    }


    const filePath = node.file_path || ''


    if (!functionsByFile.has(filePath)) {

      functionsByFile.set(filePath, [])

    }


    functionsByFile.get(filePath).push(node)

  }


  const flowNodes = []

  const positionedIds = new Set()

let currentX = 0
let currentY = 0
let rowHeight = 0
let groupsInRow = 0

const GROUPS_PER_ROW = 4
const ROW_GAP = 160

  function addNode(node, x, y) {

    flowNodes.push({

      id: node.id,

      type: 'dependency',

      position: { x, y },

      data: {

        ...node,

        label: getNodeLabel(node),

      },

      width:

        node.node_type === 'file'

          ? FILE_WIDTH

          : FUNCTION_WIDTH,

    })


    positionedIds.add(node.id)

  }


  // ----------------------------------------
  // Group functions below their source file
  // ----------------------------------------

  for (const file of files) {

    const functions =

      functionsByFile.get(file.id) || []


    const columns = Math.max(

      1,

      Math.min(
        FUNCTION_COLUMNS,
        functions.length
      )

    )


    const groupWidth = Math.max(

      FILE_WIDTH,

      columns * FUNCTION_WIDTH +

      (columns - 1) * 30

    )
    if (groupsInRow >= GROUPS_PER_ROW) {

  currentX = 0

  currentY += rowHeight + ROW_GAP

  rowHeight = 0

  groupsInRow = 0

}

const functionRows = Math.ceil(
  functions.length / columns
)

const groupHeight = functions.length

  ? 150 + functionRows * NODE_GAP

  : NODE_GAP


    addNode(
  file,
  currentX + (groupWidth - FILE_WIDTH) / 2,
  currentY
)


    functions.forEach((node, index) => {

      const column = index % columns

      const row = Math.floor(index / columns)


      addNode(

        node,

        currentX + column * (FUNCTION_WIDTH + 30),

currentY + 150 + row * NODE_GAP
      )

    })


currentX += groupWidth + GROUP_GAP

rowHeight = Math.max(
  rowHeight,
  groupHeight
)

groupsInRow += 1
  }


  // ----------------------------------------
  // Position remaining filtered nodes
  // ----------------------------------------

  const remainingNodes = filteredNodes.filter(

    (node) => !positionedIds.has(node.id)

  )


  remainingNodes.forEach((node, index) => {

    const column = index % FUNCTION_COLUMNS

    const row = Math.floor(

      index / FUNCTION_COLUMNS

    )


    addNode(

      node,

      currentX + column * (FILE_WIDTH + 30),

      row * NODE_GAP

    )

  })


  // ----------------------------------------
  // Create React Flow edges
  // ----------------------------------------

  const flowEdges = filteredEdges.map(

    (edge) => ({

      id: JSON.stringify([
  edge.source,
  edge.target,
  edge.relationship,
]),

      source: edge.source,

      target: edge.target,

      type: 'smoothstep',

      label: edge.relationship,

      animated: false,

      style: {

        stroke: getEdgeColor(
          edge.relationship
        ),

        strokeWidth: 1.5,

      },

      labelStyle: {

        fill: '#a2a2b7',

        fontSize: 10,

      },

      labelBgStyle: {

        fill: '#15151f',

        fillOpacity: 0.9,

      },

      markerEnd: {

        type: 'arrowclosed',

        color: getEdgeColor(
          edge.relationship
        ),

      },

      data: {

        ...edge,

      },

    })

  )


  return {

    nodes: flowNodes,

    edges: flowEdges,

  }

}
