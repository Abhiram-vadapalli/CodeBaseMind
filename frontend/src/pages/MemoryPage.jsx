import { useState } from 'react'

import { useNavigate } from 'react-router-dom'

import {

  History,

  GitBranch,

  GitCommit,

  RefreshCw,

  Database,

  ChartNoAxesCombined,

  FolderGit2,

  Download,

  Info,

  X,
  GitPullRequest,
Sparkles,

} from 'lucide-react'

import {

  Card,

  Button,

  Badge,

  Alert,

  Select,

  Spinner,

  Skeleton,

  EmptyState,

} from '../components/ui'

import useRepository from '../hooks/useRepository'

import useRepositoryMemory from '../hooks/useRepositoryMemory'

import {

  openRepositoryChat,

} from '../utils/repositoryNavigation'

import MemoryOverview from '../components/memory/MemoryOverview'

import CommitTimeline from '../components/memory/CommitTimeline'

import HistoryAnalytics from '../components/memory/HistoryAnalytics'

import DecisionTracker from '../components/memory/DecisionTracker'

import HistoryReport from '../components/memory/HistoryReport'


const MEMORY_TABS = [

  {
    id: 'history',
    label: 'Commit History',
    icon: GitCommit,
  },

  {
    id: 'analytics',
    label: 'History Analytics',
    icon: ChartNoAxesCombined,
  },

  {
    id: 'decisions',
    label: 'Decision Tracker',
    icon: GitPullRequest,
  },

  {
    id: 'report',
    label: 'AI History Report',
    icon: Sparkles,
  },

]


const OPERATION_LABELS = {

  loading: 'Loading repository memory...',

  initializing: 'Importing Git history...',

  synchronizing: 'Synchronizing PostgreSQL memory...',

  'creating-decision': 'Recording decision...',

  'updating-decision': 'Updating decision status...',

  'loading-decisions': 'Loading decisions...',

  'searching-decisions': 'Searching decisions...',

  'generating-report': 'Generating AI history report...',

}


function MemorySkeleton() {

  return (

    <div className="space-y-5">

      <Skeleton className="h-24 rounded-xl" />

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">

        {Array.from({ length: 4 }, (_, index) => (

          <Skeleton
            key={index}
            className="h-28 rounded-xl"
          />

        ))}

      </div>

      <Skeleton className="h-72 rounded-xl" />

    </div>

  )

}


function MemoryInitialization({
  isGithubRepository,
  busy,
  initializeMemory,
}) {

  return (

    <Card className="py-12">

      <div className="mx-auto max-w-lg text-center">

        <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl bg-brand/10 text-lavender">

          <Database size={30} />

        </div>


        <h2 className="mt-5 text-lg font-semibold">

          Initialize repository memory

        </h2>


        <p className="mt-3 text-sm leading-relaxed text-secondary-text">

          Import Git commit history and synchronize it
          with PostgreSQL to explore historical changes,
          contributor activity and development decisions.

        </p>


        {isGithubRepository ? (

          <Button
            className="mt-6"
            icon={Download}
            disabled={busy}
            onClick={() => void initializeMemory()}
          >

            Initialize memory

          </Button>

        ) : (

          <Alert
            className="mt-5 text-left"
            variant="warning"
            title="GitHub repository required"
          >

            This repository does not have an associated
            GitHub source. Import a GitHub repository
            to initialize Git history memory.

          </Alert>

        )}


        <p className="mt-4 text-[11px] text-muted-text">

          Repository source files will not be modified.

        </p>

      </div>

    </Card>

  )

}


function MemoryContent() {

  const navigate = useNavigate()

  const [activeTab, setActiveTab] = useState('history')

  const { isRepositoryReady } = useRepository()


  const memory = useRepositoryMemory()


  const {

    repository,

    repositoryId,

    isGithubRepository,

    history,

    analytics,

    warnings,

    error,

    status,

    operation,

    busy,

    canCancel,

    memoryAvailable,

    memoryMissing,

    loading,

    historyLimit,

    changeHistoryLimit,

    loadMemory,

    initializeMemory,

    synchronizeMemory,

    cancelOperation,

    clearError,

  } = memory


  const handleExplainCommit = commit => {

    if (!isRepositoryReady || !repositoryId) {

      return

    }

    const question = [

      `Explain Git commit ${commit.commit_hash}.`,

      `Commit message: ${(commit.message || '').slice(0, 600)}`,

      'Describe the recorded changes and their relevance',

      'to the repository architecture.',

      'Use available Git history and source evidence.',

      'Do not invent undocumented developer intentions.',

    ].join('\n').slice(0, 2000)

    openRepositoryChat(

      navigate,

      repositoryId,

      question

    )

  }
  const handleExplainDecision = decision => {

  if (!isRepositoryReady || !repositoryId) {

    return

  }

  const question = [

    `Explain development decision #${decision.decision_id}.`,

    `Title: ${decision.title}`,

    `Status: ${decision.status}`,

    `Description: ${decision.description.slice(0, 500)}`,

    `Rationale: ${(decision.rationale || 'Not documented').slice(0, 400)}`,

    'Explain its technical implications and trade-offs.',

    'Use available repository evidence.',

    'Distinguish documented rationale from assumptions.',

  ].join('\n').slice(0, 2000)

  openRepositoryChat(

    navigate,

    repositoryId,

    question

  )

}


  if (!repository) {

    return (

      <EmptyState
        icon={FolderGit2}
        title="No repository selected"
        description="Select a repository to explore its development history."
        actionLabel="Manage repositories"
        onAction={() => navigate('/repositories')}
      />

    )

  }


  return (

    <div className="h-full min-h-0 overflow-y-auto">

      <div className="mx-auto max-w-[1600px] space-y-5 p-4 sm:p-6">

        {/* Workspace header */}

        <div className="flex flex-wrap items-start justify-between gap-4">

          <div className="flex min-w-0 items-start gap-3">

            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-brand/10 text-lavender">

              <History size={25} />

            </div>


            <div className="min-w-0">

              <h1 className="text-xl font-semibold tracking-tight sm:text-2xl">

                Repository Memory

              </h1>


              <p className="mt-1 text-xs leading-relaxed text-secondary-text">

                Understand how your repository evolved.

              </p>


              <div className="mt-3 flex flex-wrap items-center gap-2">

                <Badge variant="brand">

                  {repository.repository_name || repositoryId}

                </Badge>

                <Badge variant="default">

                  PostgreSQL

                </Badge>

                <Badge
                  variant={
                    memoryAvailable
                      ? 'success'
                      : 'default'
                  }
                >

                  {status === 'ready'
                    ? 'Memory available'
                    : status === 'partial'
                      ? 'Partial memory'
                      : 'Repository memory'}

                </Badge>

              </div>

            </div>

          </div>


          <div className="flex flex-wrap gap-2">

            <Button
              variant="outline"
              icon={RefreshCw}
              disabled={busy}
              onClick={() => void loadMemory()}
            >

              Refresh

            </Button>


            {isGithubRepository && memoryAvailable && (

              <Button
                variant="outline"
                icon={Database}
                disabled={busy}
                onClick={() => void synchronizeMemory()}
              >

                Synchronize

              </Button>

            )}

          </div>

        </div>


        {/* History scope */}

        <Card className="p-4">

          <div className="flex flex-wrap items-center justify-between gap-3">

            <div className="flex items-center gap-3">

              <GitBranch
                size={20}
                className="text-lavender"
              />

              <div>

                <p className="text-xs font-medium">

                  History analysis scope

                </p>

                <p className="mt-1 text-[11px] text-muted-text">

                  Maximum number of stored commits to analyze.

                </p>

              </div>

            </div>


            <div className="w-44">

              <Select
                value={String(historyLimit)}
                disabled={busy}
                options={[

                  { value: '25', label: '25 commits' },

                  { value: '50', label: '50 commits' },

                  { value: '100', label: '100 commits' },

                  { value: '250', label: '250 commits' },

                  { value: '500', label: '500 commits' },

                  { value: '1000', label: '1,000 commits' },

                ]}
                onChange={event => {

                  changeHistoryLimit(event.target.value)

                }}
              />

            </div>

          </div>

        </Card>


        {/* Operation status */}

        {busy && (

          <Card className="p-4">

            <div className="flex items-center gap-3">

              <Spinner size={21} />

              <div className="min-w-0 flex-1">

                <p className="text-xs font-medium">

                  {OPERATION_LABELS[operation] ||
                    'Processing repository memory...'}

                </p>

                <p className="mt-1 text-[10px] text-muted-text">

                  Please wait while the request completes.

                </p>

              </div>


              {canCancel && (

                <Button
                  size="sm"
                  variant="outline"
                  icon={X}
                  onClick={cancelOperation}
                >

                  Cancel

                </Button>

              )}

            </div>

          </Card>

        )}


        {/* Error handling */}

        {error && (

          <Alert
            variant="danger"
            title="Repository memory request failed"
          >

            <p>{error}</p>


            <div className="mt-3 flex flex-wrap gap-2">

              <Button
                size="sm"
                variant="outline"
                disabled={busy}
                onClick={() => void loadMemory()}
              >

                Retry loading

              </Button>

              <Button
                size="sm"
                variant="ghost"
                onClick={clearError}
              >

                Dismiss

              </Button>

            </div>

          </Alert>

        )}


        {/* Partial retrieval warnings */}

        {warnings.map((warning, index) => (

          <Alert
            key={`${warning}-${index}`}
            variant="warning"
            title="Memory retrieval warning"
          >

            {warning}

          </Alert>

        ))}


        {/* Initial loading */}

        {loading && !history && !analytics && (

          <MemorySkeleton />

        )}


        {/* Memory not initialized */}

        {memoryMissing && (

          <MemoryInitialization
            isGithubRepository={isGithubRepository}
            busy={busy}
            initializeMemory={initializeMemory}
          />

        )}


        {/* Available memory */}

        {memoryAvailable && (

          <>

            <MemoryOverview
              history={history}
              analytics={analytics}
            />


            {/* Workspace tabs */}

            <div
              role="tablist"
              aria-label="Repository memory sections"
              className="flex flex-wrap gap-2 rounded-xl border border-divider bg-panel p-2"
            >

              {MEMORY_TABS.map(tab => (

                <Button
                  key={tab.id}
                  role="tab"
                  aria-selected={activeTab === tab.id}
                  variant={
                    activeTab === tab.id
                      ? 'primary'
                      : 'ghost'
                  }
                  icon={tab.icon}
                  onClick={() => setActiveTab(tab.id)}
                >

                  {tab.label}

                </Button>

              ))}

            </div>


            {activeTab === 'history' && (

              history ? (

                <CommitTimeline
                  history={history}
                  onExplainCommit={
                    isRepositoryReady && !busy
                      ? handleExplainCommit
                      : undefined
                  }
                />

              ) : (

                <Alert
                  variant="warning"
                  title="Commit history unavailable"
                >

                  Refresh repository memory to retry
                  retrieving the stored commit history.

                </Alert>

              )

            )}


            {activeTab === 'analytics' && (

              analytics ? (

                <HistoryAnalytics
                  analytics={analytics}
                />

              ) : (

                <Alert
                  variant="warning"
                  title="History analytics unavailable"
                >

                  Refresh repository memory to retry
                  retrieving analytics.

                </Alert>

              )

            )}
            {activeTab === 'decisions' && (

  <DecisionTracker

    memory={memory}

    onExplainDecision={
      isRepositoryReady && !busy
        ? handleExplainDecision
        : undefined
    }

  />

)}


{activeTab === 'report' && (

  <HistoryReport memory={memory} />

)}

          </>

        )}


        {/* Recover from cancelled or failed initial load */}

        {!busy &&
          !memoryAvailable &&
          !memoryMissing && (

            <Card className="py-8 text-center">

              <p className="text-sm text-secondary-text">

                Repository memory has not been loaded.

              </p>

              <Button
                className="mt-4"
                variant="outline"
                icon={RefreshCw}
                onClick={() => void loadMemory()}
              >

                Load memory

              </Button>

            </Card>

          )}


        {/* Scope notice */}

        <div className="flex items-start gap-2 rounded-xl border border-divider bg-panel/50 p-3">

          <Info
            size={16}
            className="shrink-0 text-muted-text"
          />

          <p className="text-[11px] leading-relaxed text-muted-text">

            Synchronization stores existing cloned Git history.
            It does not automatically fetch newer remote commits.
            Historical records do not necessarily establish
            developer intentions. Cancelling a request does
            not guarantee cancellation of backend processing.

          </p>

        </div>

      </div>

    </div>

  )

}


export default function MemoryPage() {

  const {

    activeRepositoryId,

    initialized,

    loading,

  } = useRepository()


  if (!initialized && loading) {

    return (

      <div className="p-6">

        <MemorySkeleton />

      </div>

    )

  }


  return (

    <MemoryContent
      key={activeRepositoryId || 'no-repository'}
    />

  )

}