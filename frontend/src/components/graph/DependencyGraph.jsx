
import {
  useState,
  useEffect,
  useMemo,
  useCallback,
  useRef,
} from 'react'

import {
  ReactFlow,
  ReactFlowProvider,
  Background,
  BackgroundVariant,
  Controls,
  MiniMap,
  Panel,
  useNodesState,
  useReactFlow,
  useNodesInitialized,
} from '@xyflow/react'

import {
  SearchX,
  Network,
  LoaderCircle,
} from 'lucide-react'

import '@xyflow/react/dist/style.css'

import DependencyNode from './DependencyNode'

import GraphToolbar from './GraphToolbar'

import {
  createGraphLayout,
} from '../../utils/graphLayout'

import {
  Button,
} from '../ui'

import {
  IMPACT_COLORS,
  createImpactNodeMap,
} from '../../utils/impactNavigation'


const NODE_TYPES = {

  dependency: DependencyNode,

}


const DEFAULT_RELATIONSHIPS = [

  'imports',

  'defines',

  'calls',

]


// ----------------------------------------
// Graph canvas
// ----------------------------------------

function GraphCanvas({
  graph,
  selectedNode,
  onSelectNode,
  onClearSelection,
  onRegenerate,
  generating,
  focusRequest,
  impact = null,
}) {
  const [search, setSearch] =
    useState('')


  const [showFunctions, setShowFunctions] =
    useState(true)


  const [relationships, setRelationships] =
    useState(DEFAULT_RELATIONSHIPS)


  const [layoutVersion, setLayoutVersion] =
    useState(0)


 const {
  fitView,
  getNode,
  setCenter,
} = useReactFlow()

const nodesInitialized = useNodesInitialized()

const lastFocusRequest = useRef(null)


  // ----------------------------------------
  // Build visible graph
  // ----------------------------------------

  const layout = useMemo(() => (

    createGraphLayout(

      graph,

      {

        showFunctions,

        relationships,

        search,

      }

    )

  ), [

    graph,

    showFunctions,

    relationships,

    search,

  ])


  const [

    nodes,

    setNodes,

    onNodesChange,

  ] = useNodesState(layout.nodes)


  const selectedId =
    selectedNode?.id || null

    useEffect(() => {

  if (!focusRequest?.nodeId) return

  setSearch('')

  setShowFunctions(true)

  setRelationships(DEFAULT_RELATIONSHIPS)

}, [focusRequest])


  // ----------------------------------------
  // Synchronize layout and preserve positions
  // ----------------------------------------

  useEffect(() => {

  setNodes(layout.nodes)

}, [layout.nodes, setNodes])


  // ----------------------------------------
  // Selected node highlighting
  // ----------------------------------------

  const impactNodeMap = useMemo(
  () => createImpactNodeMap(impact),
  [impact]
)

const impactActive = Boolean(impact?.targetNode)


// ----------------------------------------
// Node highlighting
// ----------------------------------------

const displayNodes = useMemo(() => (

  nodes.map(node => {

    const impactType =
      impactNodeMap.get(node.id) || null

    const isSelected =
      node.id === selectedId

    return {

      ...node,

      selected: isSelected,

      data: {
        ...node.data,
        impactType,
      },

      style: {
        ...node.style,

        opacity:
          impactActive &&
          !impactType &&
          !isSelected
            ? 0.3
            : 1,
      },

    }

  })

), [
  nodes,
  selectedId,
  impactNodeMap,
  impactActive,
])


// ----------------------------------------
// Edge highlighting
// ----------------------------------------

const displayEdges = useMemo(() => (

  layout.edges.map(edge => {

    const connected =
      edge.source === selectedId ||
      edge.target === selectedId

    const sourceImpact =
      impactNodeMap.get(edge.source)

    const targetImpact =
      impactNodeMap.get(edge.target)

    const relationship =
      edge.data?.relationship || edge.label

    const impactRelationship =
      relationship === 'imports' ||
      relationship === 'calls'

    const impactEdge = Boolean(
      impactActive &&
      sourceImpact &&
      targetImpact &&
      impactRelationship
    )

    const edgeColor = impactEdge
      ? IMPACT_COLORS[sourceImpact]
      : null

    return {

      ...edge,

      animated: impactActive
        ? impactEdge
        : Boolean(selectedId && connected),

      style: {

        ...edge.style,

        stroke:
          edgeColor || edge.style?.stroke,

        strokeWidth:
          impactEdge || connected
            ? 2.5
            : 1.5,

        opacity: impactActive
          ? impactEdge
            ? 1
            : 0.15
          : selectedId && !connected
            ? 0.25
            : 1,

      },

      markerEnd:
        impactEdge &&
        typeof edge.markerEnd === 'object' &&
        edge.markerEnd
          ? {
              ...edge.markerEnd,
              color: edgeColor,
            }
          : edge.markerEnd,

    }

  })

), [
  layout.edges,
  selectedId,
  impactNodeMap,
  impactActive,
])
  // ----------------------------------------
  // Fit graph after layout changes
  // ----------------------------------------

  useEffect(() => {

  if (!nodesInitialized || !layout.nodes.length) {
    return
  }

  const pendingFocus =

    focusRequest &&

    lastFocusRequest.current !== focusRequest


  if (pendingFocus) {
    return
  }


  const frame = requestAnimationFrame(() => {

    void fitView({
      padding: 0.2,
      duration: 350,
      maxZoom: 1.2,
    })

  })


  return () => cancelAnimationFrame(frame)

}, [
  layout.nodes,
  layoutVersion,
  fitView,
  nodesInitialized,
  focusRequest,
])

useEffect(() => {

  if (
    !focusRequest?.nodeId ||
    !nodesInitialized ||
    lastFocusRequest.current === focusRequest
  ) {
    return
  }


  const nodeIsVisible = nodes.some(
    node => node.id === focusRequest.nodeId
  )

  if (!nodeIsVisible) return


  const frame = requestAnimationFrame(() => {

    const node = getNode(focusRequest.nodeId)

    if (!node) return


    const width =
      node.measured?.width ||
      node.width ||
      250

    const height =
      node.measured?.height ||
      node.height ||
      90


    lastFocusRequest.current = focusRequest


    void setCenter(

      node.position.x + width / 2,

      node.position.y + height / 2,

      {
        zoom: 1.15,
        duration: 450,
      }

    )

  })


  return () => cancelAnimationFrame(frame)

}, [
  focusRequest,
  nodesInitialized,
  nodes,
  getNode,
  setCenter,
])
  // ----------------------------------------
  // Toolbar actions
  // ----------------------------------------

  const handleFitView = useCallback(() => {

    void fitView({

      padding: 0.2,

      duration: 400,

      maxZoom: 1.2,

    })

  }, [fitView])


  const handleResetLayout = () => {

    setNodes(layout.nodes)

    setLayoutVersion(
      (previous) => previous + 1
    )

  }


  const handleToggleRelationship = (
    relationship
  ) => {

    setRelationships((previous) => (

      previous.includes(relationship)

        ? previous.filter(
            (item) => item !== relationship
          )

        : [...previous, relationship]

    ))

  }


  const handleClearFilters = () => {

    setSearch('')

    setShowFunctions(true)

    setRelationships(DEFAULT_RELATIONSHIPS)

  }


  const handleNodeClick = (
    event,
    node
  ) => {

    onSelectNode(node.id)

  }


  // ----------------------------------------
  // Minimap colors
  // ----------------------------------------

 const getMiniMapColor = node => {

  const impactType =
    impactNodeMap.get(node.id)

  if (impactActive) {

    return IMPACT_COLORS[impactType] ||
      '#343447'

  }

  if (node.data.node_type === 'function') {
    return '#60a5fa'
  }

  if (node.id.endsWith('.ipynb')) {
    return '#fb923c'
  }

  return '#9472f5'
}


  const hasVisibleNodes =
    layout.nodes.length > 0


  return (

    <div className="flex h-full min-h-0 min-w-0 flex-col overflow-hidden rounded-2xl border border-divider bg-void">

      <GraphToolbar

        search={search}

        onSearchChange={setSearch}

        showFunctions={showFunctions}

        onToggleFunctions={() =>
          setShowFunctions(
            (previous) => !previous
          )
        }

        relationships={relationships}

        onToggleRelationship={
          handleToggleRelationship
        }

        onFitView={handleFitView}

        onResetLayout={handleResetLayout}

        onRegenerate={onRegenerate}

        generating={generating}

        visibleNodes={layout.nodes.length}

        visibleEdges={layout.edges.length}

        totalNodes={graph.nodes.length}

      />


      <div className="relative min-h-0 flex-1">

        <ReactFlow

          nodes={displayNodes}

          edges={displayEdges}

          nodeTypes={NODE_TYPES}

          onNodesChange={onNodesChange}

          onNodeClick={handleNodeClick}

          onPaneClick={onClearSelection}

          nodesDraggable={!generating}

          nodesConnectable={false}

          elementsSelectable

          edgesReconnectable={false}

          deleteKeyCode={null}

          minZoom={0.05}

          maxZoom={2.5}

          panOnDrag

          zoomOnScroll

          zoomOnPinch

          fitView

          fitViewOptions={{
            padding: 0.2,
            maxZoom: 1.2,
          }}
onlyRenderVisibleElements
className="dependency-flow dark"

        >

          <Background

            variant={BackgroundVariant.Dots}

            gap={22}

            size={1}

            color="#343447"

            bgColor="#090a10"

          />


          {hasVisibleNodes && (

            <>

              <Controls
                position="bottom-left"
                showInteractive={false}
              />


              <MiniMap

                position="bottom-right"

                nodeColor={getMiniMapColor}

                nodeStrokeWidth={2}

                nodeBorderRadius={5}

                maskColor="rgba(9,10,16,0.65)"

                bgColor="#15151f"

                pannable

                zoomable

                style={{

                  width: 150,

                  height: 105,

                  borderRadius: 10,

                  border: '1px solid #29293a',

                }}

              />

            </>

          )}


          <Panel position="top-left">

            <div className="flex items-center gap-2 rounded-lg border border-divider bg-panel/90 px-3 py-2 text-[10px] text-secondary-text">

              <Network
                size={13}
                className="text-lavender"
              />

{impactActive
  ? 'Change impact visualization'
  : 'Dependency explorer'}
            </div>

          </Panel>

        </ReactFlow>


        {/* Empty search result */}

        {!hasVisibleNodes && !generating && (

          <div className="absolute inset-0 z-10 flex items-center justify-center bg-void/70 p-6">

            <div className="max-w-sm text-center">

              <SearchX
                size={38}
                className="mx-auto mb-4 text-muted-text"
              />


              <h3 className="text-sm font-semibold">

                No matching nodes

              </h3>


              <p className="mt-2 text-xs leading-relaxed text-secondary-text">

                Try changing the search query
                or enabling additional node types.

              </p>


              <Button
                size="sm"
                variant="outline"
                className="mt-4"
                onClick={handleClearFilters}
              >

                Reset filters

              </Button>

            </div>

          </div>

        )}


        {/* Regeneration overlay */}

        {generating && (

          <div
            className="absolute inset-0 z-20 flex items-center justify-center bg-void/80 backdrop-blur-sm"
            role="status"
          >

            <div className="text-center">

              <LoaderCircle
                size={32}
                className="mx-auto animate-spin text-lavender"
              />


              <p className="mt-4 text-sm font-medium">

                Regenerating dependency graph

              </p>


              <p className="mt-2 text-xs text-secondary-text">

                Analyzing files and function relationships...

              </p>

            </div>

          </div>

        )}

      </div>

    </div>

  )

}


// ----------------------------------------
// React Flow provider
// ----------------------------------------

export default function DependencyGraph(props) {

  return (

    <ReactFlowProvider>

      <GraphCanvas {...props} />

    </ReactFlowProvider>

  )

}
