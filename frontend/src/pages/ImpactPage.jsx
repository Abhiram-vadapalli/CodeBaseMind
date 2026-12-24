
import { useState, useEffect, useRef } from 'react'

import {
  useNavigate,
  useLocation,
} from 'react-router-dom'

import {
  GitBranch,
  FolderGit2,
  Network,
  Sparkles,
  LoaderCircle,
  ShieldCheck,
  FileCode2,
  AlertTriangle,
  RefreshCw,
  ArrowLeft,
} from 'lucide-react'

import useRepository from '../hooks/useRepository'
import useDependencyGraph from '../hooks/useDependencyGraph'
import useImpactAnalysis from '../hooks/useImpactAnalysis'

import ImpactForm from '../components/impact/ImpactForm'
import ImpactResults from '../components/impact/ImpactResults'

import {
  Card,
  Button,
  Badge,
  Alert,
  EmptyState,
  Skeleton,
} from '../components/ui'

import {
  isRepositoryNavigationMatch,
  isValidNavigationTarget,
  openDependencyExplorer,
} from '../utils/repositoryNavigation'


// ----------------------------------------
// Analysis information
// ----------------------------------------

function AnalysisInformation() {
  const items = [
    {
      icon: Network,
      title: 'Dependency traversal',
      description:
        'Identify detected relationships between the selected target and other repository components.',
    },
    {
      icon: FileCode2,
      title: 'Affected components',
      description:
        'Discover files and functions that may be affected by the proposed modification.',
    },
    {
      icon: AlertTriangle,
      title: 'Risk assessment',
      description:
        'Understand potential compatibility issues and unintended consequences.',
    },
    {
      icon: Sparkles,
      title: 'AI recommendations',
      description:
        'Receive guidance for implementing and validating the proposed change.',
    },
  ]

  return (
    <Card>
      <h2 className="text-sm font-semibold">
        What will be analyzed?
      </h2>

      <div className="mt-5 space-y-5">
        {items.map(item => {
          const Icon = item.icon

          return (
            <div
              key={item.title}
              className="flex items-start gap-3"
            >
              <div className="rounded-lg border border-brand/15 bg-brand/5 p-2.5 text-lavender">
                <Icon size={18} />
              </div>

              <div>
                <h3 className="text-xs font-medium">
                  {item.title}
                </h3>

                <p className="mt-1 text-[11px] leading-relaxed text-secondary-text">
                  {item.description}
                </p>
              </div>
            </div>
          )
        })}
      </div>

      <div className="mt-6 flex items-start gap-3 rounded-xl border border-success/20 bg-success/5 p-3">
        <ShieldCheck
          size={18}
          className="shrink-0 text-success"
        />

        <div>
          <p className="text-xs font-medium text-success">
            Read-only analysis
          </p>

          <p className="mt-1 text-[11px] leading-relaxed text-secondary-text">
            Your repository files remain unchanged
            throughout the analysis.
          </p>
        </div>
      </div>
    </Card>
  )
}


// ----------------------------------------
// Main page content
// ----------------------------------------

function ImpactContent() {
  const navigate = useNavigate()
  const location = useLocation()

  // Impact analysis state

  const {
    repository,
    repositoryId,
    analysis,
    result,
    error,
    isAnalyzing,
    isCompleted,
    isFailed,
    isCancelled,
    runAnalysis,
    cancelAnalysis,
    retryAnalysis,
    resetAnalysis,
  } = useImpactAnalysis()


  // Dependency graph state

  const {
    graph,
    graphAvailable,
    graphMissing,
    loading: graphLoading,
    generating: graphGenerating,
    error: graphError,
    loadGraph,
    regenerateGraph,
  } = useDependencyGraph()


  // Form state

  const [targetNode, setTargetNode] = useState('')

  const [proposedChange, setProposedChange] =
    useState('')

  const [navigationWarning, setNavigationWarning] =
    useState('')

  const consumedNavigation = useRef(null)


  // ----------------------------------------
  // Select target from dependency navigation
  // ----------------------------------------

  useEffect(() => {

  const state = location.state

  if (!state?.targetNode) return

  if (
    consumedNavigation.current === location.key
  ) {
    return
  }

  if (!repositoryId) {
    return
  }

  if (
    !isRepositoryNavigationMatch(
      state,
      repositoryId
    )
  ) {

    consumedNavigation.current = location.key

    setNavigationWarning(
      'The requested target belongs to a different repository.'
    )

    return

  }

  if (!isValidNavigationTarget(state.targetNode)) {

    consumedNavigation.current = location.key

    setNavigationWarning(
      'The requested target is invalid.'
    )

    return

  }

  if (graphLoading || graphGenerating || isAnalyzing) {
    return
  }

  if (!graphAvailable) {

    setNavigationWarning(
      'Generate the dependency graph to select the requested target.'
    )

    return

  }

  consumedNavigation.current = location.key

  const exists = (graph?.nodes || []).some(
    node => node.id === state.targetNode
  )

  if (exists) {

    resetAnalysis()

    setTargetNode(state.targetNode)

    setProposedChange('')

    setNavigationWarning('')

  } else {

    resetAnalysis()

    setTargetNode('')

    setProposedChange('')

    setNavigationWarning(
      'The requested target is not present in the current dependency graph. Select another target.'
    )

  }

}, [
  location.key,
  location.state,
  repositoryId,
  graphAvailable,
  graphLoading,
  graphGenerating,
  graph,
  isAnalyzing,
  resetAnalysis,
])

  // ----------------------------------------
  // Form handlers
  // ----------------------------------------

  const handleTargetChange = value => {
    setTargetNode(value)
    setNavigationWarning('')
    resetAnalysis()
  }


  const handleProposedChange = value => {
    setProposedChange(value)
    resetAnalysis()
  }


  const handleReset = () => {
    setTargetNode('')
    setProposedChange('')
    setNavigationWarning('')
    resetAnalysis()
  }


  const handleRunAnalysis = (target, change) => {
    const exists = (graph?.nodes || []).some(
      node => node.id === target
    )

    if (!exists) {
      setNavigationWarning(
        'Select a valid target from the dependency graph.'
      )

      return
    }

    setNavigationWarning('')

    void runAnalysis(target, change)
  }


  const handleGenerateGraph = () => {
    if (isAnalyzing) return

    handleReset()

    void regenerateGraph()
  }


  // ----------------------------------------
  // No active repository
  // ----------------------------------------

  if (!repository) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center p-6">
        <EmptyState
          icon={FolderGit2}
          title="No repository selected"
          description="Select a repository before analyzing the consequences of a proposed code change."
          actionLabel="Manage repositories"
          onAction={() => navigate('/repositories')}
        />
      </div>
    )
  }


  const nodes = graph?.nodes || []

  const hasNodes = nodes.length > 0

  const formDisabled =
    graphLoading ||
    graphGenerating ||
    !graphAvailable ||
    !hasNodes


  return (
    <div className="ambient-background min-h-full">
      <div className="mx-auto max-w-[1600px] space-y-6 p-4 sm:p-6 lg:p-8">

        {/* Page header */}

        <header className="flex flex-wrap items-start justify-between gap-4">
          <div className="min-w-0">

            <div className="mb-3 flex items-center gap-2">
              <GitBranch
                size={17}
                className="text-lavender"
              />

              <span className="text-[10px] font-semibold uppercase tracking-wider text-lavender">
                AI intelligence
              </span>
            </div>

            <h1 className="text-2xl font-semibold tracking-tight sm:text-3xl">
              Change Impact Simulator
            </h1>

            <p className="mt-2 max-w-2xl text-sm leading-relaxed text-secondary-text">
              Understand the potential consequences of
              modifying a file or function before
              implementing the change.
            </p>

            <div className="mt-3 flex flex-wrap gap-2">
              <Badge variant="brand">
                {repository.repository_name}
              </Badge>

              <Badge variant="default">
                Static analysis
              </Badge>

              <Badge variant="default">
                AI reasoning
              </Badge>
            </div>

          </div>

          <Button
            variant="outline"
            icon={ArrowLeft}
onClick={() =>
  openDependencyExplorer(
    navigate,
    repositoryId
  )
}          >
            Dependency graph
          </Button>
        </header>


        {/* Navigation warning */}

        {navigationWarning && (
          <Alert
            variant="warning"
            title="Target selection"
          >
            {navigationWarning}
          </Alert>
        )}


        {/* Graph error */}

        {graphError && (
          <Alert
            variant="danger"
            title="Dependency graph unavailable"
          >
            <p>{graphError}</p>

            <div className="mt-3 flex flex-wrap gap-2">

              <Button
                size="sm"
                variant="outline"
                disabled={
                  graphLoading ||
                  graphGenerating ||
                  isAnalyzing
                }
                onClick={() => void loadGraph()}
              >
                Reload graph
              </Button>

              <Button
                size="sm"
                variant="outline"
                disabled={
                  graphLoading ||
                  graphGenerating ||
                  isAnalyzing
                }
                onClick={handleGenerateGraph}
              >
                Retry generation
              </Button>

            </div>
          </Alert>
        )}


        {/* Graph loading */}

        {graphLoading && !graphAvailable ? (

          <div className="grid gap-4 xl:grid-cols-[minmax(0,1fr)_340px]">
            <Skeleton className="h-[600px] rounded-2xl" />

            <Skeleton className="h-[400px] rounded-2xl" />
          </div>

        ) : graphGenerating && !graphAvailable ? (

          <Card className="flex min-h-[350px] flex-col items-center justify-center text-center">

            <LoaderCircle
              size={36}
              className="animate-spin text-lavender"
            />

            <h2 className="mt-5 text-sm font-semibold">
              Preparing dependency graph
            </h2>

            <p className="mt-2 max-w-sm text-xs text-secondary-text">
              Discovering files and functions available
              for impact analysis.
            </p>

          </Card>

        ) : graphMissing ? (

          <Card className="flex min-h-[350px] flex-col items-center justify-center text-center">

            <Network
              size={40}
              className="text-lavender"
            />

            <h2 className="mt-5 text-base font-semibold">
              Dependency graph required
            </h2>

            <p className="mt-2 max-w-md text-xs leading-relaxed text-secondary-text">
              Generate the dependency graph before
              analyzing the consequences of a code change.
            </p>

            <Button
              icon={Network}
              className="mt-5"
              onClick={handleGenerateGraph}
            >
              Generate dependency graph
            </Button>

          </Card>

        ) : graphAvailable && !hasNodes ? (

          <Card>
            <EmptyState
              icon={Network}
              title="No supported targets"
              description="The dependency graph contains no supported file or function nodes."
              actionLabel="Regenerate graph"
              onAction={handleGenerateGraph}
            />
          </Card>

        ) : graphAvailable && hasNodes ? (

          <>

            {/* Configuration */}

<div className="grid min-w-0 items-start gap-5 2xl:grid-cols-[minmax(0,1fr)_340px]">
              <ImpactForm
                nodes={nodes}
                targetNode={targetNode}
                proposedChange={proposedChange}
                onTargetChange={handleTargetChange}
                onProposedChange={handleProposedChange}
                onSubmit={handleRunAnalysis}
                onCancel={cancelAnalysis}
                onReset={handleReset}
                isAnalyzing={isAnalyzing}
                disabled={formDisabled}
              />

              <AnalysisInformation />

            </div>


            {/* Analysis progress */}

            {isAnalyzing && (
              <Card className="flex items-start gap-4">

                <LoaderCircle
                  size={26}
                  className="shrink-0 animate-spin text-lavender"
                />

                <div className="min-w-0">

                  <h2 className="text-sm font-semibold">
                    Analyzing proposed change
                  </h2>

                  <p className="mt-2 break-all font-mono text-[11px] text-lavender">
                    {analysis.targetNode}
                  </p>

                  <p className="mt-2 text-xs leading-relaxed text-secondary-text">
                    Processing dependency relationships
                    and generating the AI impact report.
                  </p>

                </div>
              </Card>
            )}


            {/* Analysis error */}

            {isFailed && (
              <Alert
                variant="danger"
                title="Impact analysis failed"
              >

                <p>{error}</p>

                <Button
                  size="sm"
                  variant="outline"
                  icon={RefreshCw}
                  className="mt-3"
                  disabled={formDisabled}
                  onClick={() => void retryAnalysis()}
                >
                  Retry analysis
                </Button>

              </Alert>
            )}


            {/* Cancelled request */}

            {isCancelled && (
              <Alert
                variant="info"
                title="Request cancelled"
              >
                You can modify the proposed change
                and run the analysis again.
              </Alert>
            )}


            {/* Impact analysis results */}

            {isCompleted && result && (
              <ImpactResults
                result={result}
                graph={graph}
              />
            )}

          </>

        ) : null}


        {/* Scope disclaimer */}

        <p className="text-center text-[10px] leading-relaxed text-muted-text">
          Predicted consequences are based on available
          static dependency evidence and AI reasoning.
          They do not guarantee actual runtime behavior.
        </p>

      </div>
    </div>
  )
}


// ----------------------------------------
// Repository-aware page wrapper
// ----------------------------------------

export default function ImpactPage() {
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

        <Skeleton className="h-[500px] rounded-2xl" />
      </div>
    )
  }

  return (
    <ImpactContent
      key={activeRepositoryId || 'no-repository'}
    />
  )
}
