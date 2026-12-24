
import {
  useNavigate,
  useLocation,
} from 'react-router-dom'
import {

  Network,

  FolderGit2,

  FileCode2,

  Braces,

  GitBranch,

  RefreshCw,

  LoaderCircle,

  Info,

  AlertTriangle,

} from 'lucide-react'


import useRepository from '../hooks/useRepository'

import useDependencyGraph from '../hooks/useDependencyGraph'

import DependencyGraph from '../components/graph/DependencyGraph'


import {

  Button,

  Card,

  Badge,

  Alert,

  EmptyState,

  Skeleton,

} from '../components/ui'

import {
  useState,
  useMemo,
  useEffect,
  useRef,
} from 'react'

import NodeInspector from '../components/graph/NodeInspector'

import {
  getNodeNeighborhood,
} from '../utils/graphNavigation'

import {
  openChangeImpact,
  openRepositoryChat,
  normalizeRepositoryPath,
  isRepositoryNavigationMatch,
  isValidNavigationTarget,
} from '../utils/repositoryNavigation'

import ImpactGraphBanner from '../components/graph/ImpactGraphBanner'

import {
  buildImpactPaths,
} from '../utils/impactAnalytics'


// ----------------------------------------
// Graph statistics
// ----------------------------------------

function GraphStat({

  label,

  value,

  icon: Icon,

}) {

  return (

    <Card className="min-w-0 p-4">

      <div className="flex items-center justify-between gap-2">

        <span className="text-[11px] text-secondary-text">

          {label}

        </span>


        <Icon
          size={17}
          className="shrink-0 text-lavender"
        />

      </div>


      <p className="mt-3 text-2xl font-semibold tabular-nums">

        {value}

      </p>

    </Card>

  )

}


// ----------------------------------------
// Graph legend
// ----------------------------------------

function GraphLegend() {

  const items = [

    {
      label: 'File node',
      color: '#b6a1ff',
    },

    {
      label: 'Function node',
      color: '#60a5fa',
    },

    {
      label: 'Notebook node',
      color: '#fb923c',
    },

    {
      label: 'Imports',
      color: '#9472f5',
      edge: true,
    },

    {
      label: 'Defines',
      color: '#60a5fa',
      edge: true,
    },

    {
      label: 'Calls',
      color: '#57d6ad',
      edge: true,
    },

  ]


  return (

    <div className="flex flex-wrap items-center gap-x-5 gap-y-3 rounded-xl border border-divider bg-panel px-4 py-3">

      <span className="text-[10px] font-semibold uppercase tracking-wider text-muted-text">

        Legend

      </span>


      {items.map((item) => (

        <div
          key={item.label}
          className="flex items-center gap-2"
        >

          <span
            className={
              item.edge
                ? 'h-0.5 w-5 rounded-full'
                : 'h-2.5 w-2.5 rounded-sm'
            }
            style={{
              backgroundColor: item.color,
            }}
          />


          <span className="text-[10px] text-secondary-text">

            {item.label}

          </span>

        </div>

      ))}

    </div>

  )

}


// ----------------------------------------
// Main page content
// ----------------------------------------

function DependenciesContent() {

  const navigate = useNavigate()
  const location = useLocation()
  const [bugNavigationWarning, setBugNavigationWarning] =
  useState('')

const consumedBugNavigation = useRef(null)


 const {
  repository,
  graph,
  analysis,
  statistics,
  loading,
  generating,
  error,
  graphMissing,
  graphAvailable,
  selectedNode,
  selectedConnections,
  selectNode,
  clearSelection,
  loadGraph,
  regenerateGraph,
} = useDependencyGraph()


const [neighborhoodMode, setNeighborhoodMode] =
  useState(false)

const [focusRequest, setFocusRequest] =
  useState(null)

const [impactMode, setImpactMode] =
  useState(null)

const [impactWarning, setImpactWarning] =
  useState('')

const consumedImpactNavigation =
  useRef(null)

// ----------------------------------------
// Receive impact navigation
// ----------------------------------------

useEffect(() => {

  const state = location.state

  if (state?.source !== 'impact-analysis') {
    return
  }

  if (
    consumedImpactNavigation.current ===
    location.key
  ) {
    return
  }

  if (!repository) return

 if (
  !isRepositoryNavigationMatch(
    state,
    repository.repository_id
  )
) {

    consumedImpactNavigation.current =
      location.key

    setImpactMode(null)

    setImpactWarning(
      'These impact results belong to another repository.'
    )

    return
  }

if (loading || generating) {
  return
}

if (loading || generating) {
  return
}

if (!graphAvailable) {

  setImpactWarning(
    'Generate the dependency graph before displaying impact results.'
  )

  return

}
  consumedImpactNavigation.current =
    location.key

  const impact = state.impact

  if (
  !isValidNavigationTarget(impact?.targetNode) ||
  !Array.isArray(impact.directImpact) ||
  !Array.isArray(impact.indirectImpact) ||
  !impact.directImpact.every(isValidNavigationTarget) ||
  !impact.indirectImpact.every(isValidNavigationTarget)
) {

    setImpactMode(null)

    setImpactWarning(
      'Invalid impact navigation data.'
    )

    return
  }

  const paths = buildImpactPaths(
    graph,
    impact.targetNode
  )

  const direct = new Set(
    impact.directImpact
  )

  const indirect = new Set(
    impact.indirectImpact
  )

  const graphMatches =
    paths.has(impact.targetNode) &&
    paths.size - 1 ===
      direct.size + indirect.size &&
    [...direct].every(id =>
      paths.get(id)?.distance === 1
    ) &&
    [...indirect].every(id =>
      (paths.get(id)?.distance || 0) > 1
    )

  if (!graphMatches) {

    setImpactMode(null)

    setImpactWarning(
      'The dependency graph no longer matches these impact results. Run impact analysis again.'
    )

    return
  }

  const requestedFocus =
    impact.focusNode || impact.targetNode

  const focusNode =
    paths.has(requestedFocus)
      ? requestedFocus
      : impact.targetNode

  setImpactWarning('')

  setNeighborhoodMode(false)

  setImpactMode({
    targetNode: impact.targetNode,
    directImpact: [...direct],
    indirectImpact: [...indirect],
  })

  selectNode(focusNode)

  setFocusRequest({
    nodeId: focusNode,
  })

}, [
  location.key,
  location.state,
  repository,
  graph,
  graphAvailable,
  loading,
  generating,
  selectNode,
])

// ----------------------------------------
// Bug investigation graph navigation
// ----------------------------------------

// ----------------------------------------
// Repository file navigation
// ----------------------------------------

useEffect(() => {

  const state = location.state

  if (
    !state ||
    !Object.prototype.hasOwnProperty.call(
      state,
      'focusFile'
    )
  ) {
    return
  }

  if (
    consumedBugNavigation.current === location.key
  ) {
    return
  }

  if (!repository || loading || generating) {
    return
  }

  if (
    !isRepositoryNavigationMatch(
      state,
      repository.repository_id
    )
  ) {

    consumedBugNavigation.current = location.key

    setBugNavigationWarning(
      'The selected file belongs to another repository.'
    )

    return

  }

  if (!isValidNavigationTarget(state.focusFile)) {

    consumedBugNavigation.current = location.key

    setBugNavigationWarning(
      'No valid file path was provided.'
    )

    return

  }

  if (!graphAvailable) {

    setBugNavigationWarning(
      'Generate the dependency graph to locate the selected file.'
    )

    return

  }

  consumedBugNavigation.current = location.key

  const requestedFile = state.focusFile

  const normalizedFile =
    normalizeRepositoryPath(requestedFile)

  const matchingNode = (graph?.nodes || []).find(node => {

    if (
      node.node_type !== 'file' &&
      node.node_type !== 'notebook'
    ) {
      return false
    }

    return (
      normalizeRepositoryPath(node.id) === normalizedFile ||
      normalizeRepositoryPath(node.file_path) === normalizedFile
    )

  })

  if (!matchingNode) {

    setBugNavigationWarning(
      `The file "${requestedFile}" is not represented in the current dependency graph.`
    )

    return

  }

  setBugNavigationWarning('')

  setImpactMode(null)

  setImpactWarning('')

  setNeighborhoodMode(false)

  selectNode(matchingNode.id)

  setFocusRequest({
    nodeId: matchingNode.id,
  })

}, [
  location.key,
  location.state,
  repository,
  graph,
  graphAvailable,
  loading,
  generating,
  selectNode,
])
// Determine whether neighborhood mode is active.

const neighborhoodActive =
  neighborhoodMode && Boolean(selectedNode)


// Determine which graph should be displayed.

const visibleGraph = useMemo(() => {

  if (!neighborhoodActive) {
    return graph
  }

  return getNodeNeighborhood(
    graph,
    selectedNode.id
  )

}, [
  graph,
  selectedNode,
  neighborhoodActive,
])


// Select a node directly from the graph.

const handleSelectNode = (nodeId) => {
  setFocusRequest(null)
  selectNode(nodeId)
}


// Navigate to a connected node from the inspector.

const handleNavigateToNode = (nodeId) => {

  selectNode(nodeId)

  setFocusRequest({
    nodeId,
  })

}


// Focus the currently selected node.

const handleFocusNode = (nodeId) => {

  setFocusRequest({
    nodeId,
  })

}


// Clear the current selection.

const handleClearSelection = () => {

  clearSelection()

  setNeighborhoodMode(false)

  setFocusRequest(null)

}


// Toggle neighborhood exploration.

const handleToggleNeighborhood = () => {

  if (!selectedNode) return

  setNeighborhoodMode(
    previous => !previous
  )

  setFocusRequest(null)

}


// Regenerate graph and reset navigation state.

// ----------------------------------------
// Impact visualization actions
// ----------------------------------------

const handleClearImpact = () => {

  setImpactMode(null)

  setImpactWarning('')

  handleClearSelection()
}


const handleFocusImpactTarget = () => {

  if (!impactMode?.targetNode) return

  setNeighborhoodMode(false)

  selectNode(impactMode.targetNode)

  setFocusRequest({
    nodeId: impactMode.targetNode,
  })
}


// ----------------------------------------
// Reload and regenerate graph
// ----------------------------------------

const handleRefreshGraph = () => {

  handleClearImpact()

  void loadGraph()
}


const handleRegenerate = () => {

  handleClearImpact()

  void regenerateGraph()
}


// Navigate to Change Impact Simulator.

const handleAnalyzeImpact = (node) => {
  openChangeImpact(navigate, repository?.repository_id, node)
}

const handleExplainNode = (node) => {
  if (!node?.id || !repository) return

  const question = [
    `Explain the ${node.node_type || 'code node'}`,
    `"${node.id}".`,
    'Describe its purpose, implementation,',
    'relationships with other components,',
    'and its role in the repository.',
    'Support your explanation using available source evidence.',
  ].join(' ')

  openRepositoryChat(navigate, repository.repository_id, question)
}

  if (!repository) {

    return (

      <div className="flex min-h-[60vh] items-center justify-center p-6">

        <EmptyState

          icon={FolderGit2}

          title="No repository selected"

          description="Select or import a repository to analyze its file and function dependencies."

          actionLabel="Manage repositories"

          onAction={() =>
            navigate('/repositories')
          }

        />

      </div>

    )

  }


const hasNodes =
  (graph?.nodes?.length || 0) > 0


  return (

    <div className="ambient-background min-h-full">

      <div className="mx-auto max-w-[1800px] space-y-5 p-4 sm:p-6 lg:p-8">

        {/* Page header */}

        <header className="flex flex-wrap items-start justify-between gap-4">

          <div className="min-w-0">

            <div className="mb-3 flex items-center gap-2">

              <Network
                size={17}
                className="text-lavender"
              />


              <span className="text-[10px] font-semibold uppercase tracking-wider text-lavender">

                Repository exploration

              </span>

            </div>


            <h1 className="text-2xl font-semibold tracking-tight sm:text-3xl">

              Dependency graph

            </h1>


            <p className="mt-2 max-w-xl text-sm leading-relaxed text-secondary-text">

              Visualize relationships between source files,
              function definitions and detected function calls.

            </p>


            <div className="mt-3 flex flex-wrap items-center gap-2">

              <Badge variant="brand">

                {repository.repository_name}

              </Badge>


              <Badge variant="default">

                Python AST

              </Badge>


              <Badge variant="default">

                NetworkX

              </Badge>

            </div>

          </div>


          <Button
            variant="outline"
            icon={RefreshCw}
            disabled={loading || generating}
onClick={handleRefreshGraph}          >

            Refresh

          </Button>

        </header>


        {/* Analysis scope */}

        <div className="flex items-start gap-3 rounded-xl border border-brand/20 bg-brand/5 p-4">

          <Info
            size={18}
            className="shrink-0 text-lavender"
          />


          <div>

            <p className="text-xs font-medium">

              Dependency analysis scope

            </p>


            <p className="mt-1 text-[11px] leading-relaxed text-secondary-text">

              Currently supports Python files and Python
              code extracted from Jupyter notebooks.
              Detected relationships are based on static
              analysis and may be incomplete or ambiguous.

            </p>

          </div>

        </div>
        {impactWarning && (

  <Alert
    variant="warning"
    title="Impact visualization unavailable"
  >
    {impactWarning}
  </Alert>

)}

{bugNavigationWarning && (

  <Alert

    variant="warning"

title="Repository file navigation"
  >

    <p>{bugNavigationWarning}</p>

    <Button

      size="sm"

      variant="outline"

      className="mt-3"

      onClick={() =>
        setBugNavigationWarning('')
      }

    >

      Dismiss

    </Button>

  </Alert>

)}


        {/* Backend error */}

        {error && (

          <Alert
            variant="danger"
            title="Dependency analysis error"
          >

            <p>{error}</p>


            <div className="mt-3 flex flex-wrap gap-2">

              <Button
                size="sm"
                variant="outline"
                disabled={generating || loading}
onClick={handleRefreshGraph}              >

                Reload saved graph

              </Button>


              <Button
                size="sm"
                variant="outline"
                disabled={generating || loading}
                onClick={handleRegenerate}
              >

                Retry analysis

              </Button>

            </div>

          </Alert>

        )}


        {/* Graph loading */}

        {loading && !graphAvailable ? (

          <div className="space-y-4">

            <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">

              {Array.from({ length: 4 }).map(
                (_, index) => (

                  <Skeleton
                    key={index}
                    className="h-24 rounded-xl"
                  />

                )
              )}

            </div>


            <Skeleton className="h-[550px] rounded-2xl" />

          </div>

        ) : generating && !graphAvailable ? (

          <Card className="flex min-h-[440px] flex-col items-center justify-center text-center">

            <LoaderCircle
              size={42}
              className="animate-spin text-lavender"
            />


            <h2 className="mt-5 text-base font-semibold">

              Analyzing repository dependencies

            </h2>


            <p className="mt-2 max-w-md text-xs leading-relaxed text-secondary-text">

              Extracting Python imports, function definitions
              and function calls before building the graph.

            </p>

          </Card>

        ) : graphMissing ? (

          <Card className="flex min-h-[440px] flex-col items-center justify-center text-center">

            <div className="rounded-2xl border border-brand/20 bg-brand/10 p-5 text-lavender">

              <Network size={42} />

            </div>


            <h2 className="mt-6 text-lg font-semibold">

              Generate your dependency graph

            </h2>


            <p className="mt-3 max-w-md text-sm leading-relaxed text-secondary-text">

              No saved dependency graph is available for
              this repository. Run static analysis to
              discover its file and function relationships.

            </p>


            <Button
              icon={Network}
              className="mt-6"
              onClick={handleRegenerate}
            >

              Generate dependency graph

            </Button>

          </Card>

        ) : graphAvailable ? (

          <>

            {/* Actual graph statistics */}

            <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">

              <GraphStat
                label="Total nodes"
                value={statistics.totalNodes}
                icon={Network}
              />


              <GraphStat
                label="File nodes"
                value={statistics.fileNodes}
                icon={FileCode2}
              />


              <GraphStat
                label="Function nodes"
                value={statistics.functionNodes}
                icon={Braces}
              />


              <GraphStat
                label="Detected relationships"
                value={statistics.totalEdges}
                icon={GitBranch}
              />

            </div>


            <GraphLegend />
            {impactMode && (

  <ImpactGraphBanner
    impact={impactMode}
    onClear={handleClearImpact}
    onFocusTarget={handleFocusImpactTarget}
  />

)}


            {/* Graph canvas */}

           
{hasNodes ? (

  <div className="grid min-w-0 items-start gap-4 2xl:grid-cols-[minmax(0,1fr)_320px]">

    {/* Graph visualization */}

    <div className="min-w-0 space-y-3">

      {neighborhoodActive && (

        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-brand/20 bg-brand/5 p-3">

          <div>

            <p className="text-xs font-medium text-lavender">
              Neighborhood exploration
            </p>

            <p className="mt-1 text-[10px] text-secondary-text">

              Showing {visibleGraph.nodes.length} of {graph.nodes.length} nodes

            </p>

          </div>

          <Button
            size="sm"
            variant="outline"
            onClick={handleToggleNeighborhood}
          >
            Show full graph
          </Button>

        </div>

      )}

<div className="
  h-[450px]
  min-w-0
  sm:h-[550px]
  xl:h-[650px]
">
        <DependencyGraph
  graph={visibleGraph}
  selectedNode={selectedNode}
  onSelectNode={handleSelectNode}
  onClearSelection={handleClearSelection}
  onRegenerate={handleRegenerate}
  generating={generating || loading}
  focusRequest={focusRequest}
  impact={impactMode}
/>

      </div>

    </div>


    {/* Node inspector */}

    <NodeInspector

      key={selectedNode?.id || 'no-selection'}

      node={selectedNode}

      connections={selectedConnections || { incoming: [], outgoing: [] }}

      onSelectNode={handleNavigateToNode}

      onClearSelection={handleClearSelection}

      onFocusNode={handleFocusNode}

      onAnalyzeImpact={handleAnalyzeImpact}

      onExplainNode={handleExplainNode}

      neighborhoodActive={neighborhoodActive}

      onToggleNeighborhood={handleToggleNeighborhood}

      disabled={generating || loading}

    />

  </div>

) : (

  <Card className="flex min-h-[350px] flex-col items-center justify-center text-center">

    <Network
      size={38}
      className="text-muted-text"
    />

    <h2 className="mt-4 text-base font-semibold">
      No supported nodes detected
    </h2>

    <p className="mt-2 max-w-md text-xs leading-relaxed text-secondary-text">

      The analysis returned an empty graph.
      This repository may not contain supported
      Python files, or its files could not be parsed.

    </p>

    <Button
      variant="outline"
      icon={RefreshCw}
      loading={generating}
      disabled={loading}
      className="mt-5"
      onClick={handleRegenerate}
    >
      Regenerate graph
    </Button>

   </Card>

)}

  </>

) : null}


{/* Skipped files */}


        {analysis?.skipped_files?.length > 0 && (

          <Card>

            <div className="flex items-center gap-2">

              <AlertTriangle
                size={18}
                className="text-warning"
              />


              <h2 className="text-sm font-semibold">

                Skipped files

              </h2>


              <Badge variant="warning">

                {analysis.skipped_files.length}

              </Badge>

            </div>


            <p className="mt-2 text-xs text-secondary-text">

              These files could not be analyzed successfully.

            </p>


            <div className="mt-4 max-h-64 space-y-2 overflow-y-auto">

              {analysis.skipped_files.map(
                (file, index) => (

                  <div
                    key={`${file.file_path}-${index}`}
                    className="rounded-lg border border-divider bg-void p-3"
                  >

                    <p className="break-all font-mono text-xs">

                      {file.file_path}

                    </p>


                    <p className="mt-2 break-words text-[11px] text-warning">

                      {file.reason}

                    </p>

                  </div>

                )
              )}

            </div>

          </Card>

        )}


        <p className="text-center text-[10px] leading-relaxed text-muted-text">

          Static dependency analysis provides structural
          evidence, not guaranteed runtime behavior.

        </p>

      </div>

    </div>

  )

}


// ----------------------------------------
// Repository-aware page wrapper
// ----------------------------------------

export default function DependenciesPage() {

  const {

    activeRepositoryId,

    initialized,

    loading,

  } = useRepository()


  if (loading && !initialized) {

    return (

      <div className="space-y-5 p-6">

        <Skeleton className="h-12 w-64" />

        <Skeleton className="h-24 rounded-xl" />

        <Skeleton className="h-[550px] rounded-2xl" />

      </div>

    )

  }


  return (

    <DependenciesContent
      key={activeRepositoryId || 'no-repository'}
    />

  )

}
