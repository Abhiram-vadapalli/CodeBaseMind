import {
  useState,
  useMemo,
} from 'react'

import { useNavigate } from 'react-router-dom'

import {
  FolderGit2,
  Plus,
  RefreshCw,
  CircleCheck,
  Clock,
  CircleAlert,
  Search,
  Trash2,
} from 'lucide-react'

import { toast } from 'sonner'

import useRepository from '../hooks/useRepository'

import useRepositoryPipeline from '../hooks/useRepositoryPipeline'

import RepositoryCard from '../components/repository/RepositoryCard'

import RepositoryFilters from '../components/repository/RepositoryFilters'

import RepositoryImportModal from '../components/repository/RepositoryImportModal'

import RepositoryProcessing from '../components/repository/RepositoryProcessing'

import PageHeader from '../components/common/PageHeader'

import { deleteRepository } from '../api/repositoryApi'

import { getErrorMessage } from '../utils/apiError'

import {
  Card,
  Button,
  Alert,
  EmptyState,
  Skeleton,
  Modal,
} from '../components/ui'


export default function RepositoriesPage() {

  const navigate = useNavigate()


  // ==========================================
  // Global project state
  // ==========================================

  const {
    repositories,
    activeRepositoryId,
    loading,
    initialized,
    error,
    warnings,
    selectRepository,
    refreshRepositories,
  } = useRepository()


  // ==========================================
  // Automatic project preparation
  // ==========================================

  const processing = useRepositoryPipeline()

  const {
    isProcessing,
    startProcessing,
    resetPipeline,
  } = processing


  // ==========================================
  // Local UI state
  // ==========================================

  const [importOpen, setImportOpen] =
    useState(false)

  const [search, setSearch] =
    useState('')

  const [source, setSource] =
    useState('all')

  const [status, setStatus] =
    useState('all')

  const [projectToRemove, setProjectToRemove] =
    useState(null)

  const [isDeleting, setIsDeleting] =
    useState(false)


  const actionsDisabled =
    isProcessing ||
    importOpen ||
    isDeleting ||
    Boolean(projectToRemove)


  // ==========================================
  // Project statistics
  // ==========================================

  const stats = useMemo(() => {

    const ready = repositories.filter(
      repository =>
        repository.ready_for_rag === true
    ).length

    const errors = repositories.filter(
      repository =>
        repository.status === 'error'
    ).length

    return {
      total: repositories.length,
      ready,
      errors,
      pending:
        repositories.length - ready - errors,
    }

  }, [repositories])


  const statCards = [
    {
      label: 'Total projects',
      value: stats.total,
      icon: FolderGit2,
      color: 'text-lavender',
    },
    {
      label: 'Ready to explore',
      value: stats.ready,
      icon: CircleCheck,
      color: 'text-success',
    },
    {
      label: 'Needs preparation',
      value: stats.pending,
      icon: Clock,
      color: 'text-warning',
    },
    {
      label: 'Needs attention',
      value: stats.errors,
      icon: CircleAlert,
      color: 'text-danger',
    },
  ]


  // ==========================================
  // Search and filtering
  // ==========================================

  const filteredRepositories = useMemo(() => {

    const query = search.trim().toLowerCase()

    return repositories.filter(repository => {

      const searchableText = [
        repository.repository_name,
        repository.repository_id,
        repository.github_url,
        repository.branch,
      ]
        .filter(Boolean)
        .join(' ')
        .toLowerCase()


      const matchesSearch =
        !query || searchableText.includes(query)


      const matchesSource =
        source === 'all' ||
        (repository.source || 'zip') === source


      let matchesStatus = true

      if (status === 'ready') {

        matchesStatus =
          repository.ready_for_rag === true

      } else if (status === 'pending') {

        matchesStatus =
          repository.ready_for_rag !== true &&
          repository.status !== 'error'

      } else if (status === 'error') {

        matchesStatus =
          repository.status === 'error'

      }


      return (
        matchesSearch &&
        matchesSource &&
        matchesStatus
      )

    })

  }, [
    repositories,
    search,
    source,
    status,
  ])


  // ==========================================
  // Select project
  // ==========================================

  const handleSelect = repository => {

    if (actionsDisabled) {
      return false
    }

    const selected = selectRepository(
      repository.repository_id
    )

    if (!selected) {

      toast.error('Unable to select project.')

      return false

    }

    return true

  }


  // ==========================================
  // Open project
  // ==========================================

  const handleOpen = repository => {

    if (actionsDisabled) {
      return
    }

    if (!repository.ready_for_rag) {

      toast.warning(
        'Please prepare your project before exploring it.'
      )

      return

    }

    if (handleSelect(repository)) {
      navigate('/')
    }

  }


  // ==========================================
  // Prepare project
  // ==========================================

  const handleProcess = repository => {

    if (actionsDisabled) {
      return
    }

    void startProcessing(
      repository.repository_id
    )

  }


  // ==========================================
  // Automatically prepare imported projects
  // ==========================================

  const handleImported = repository => {

    setImportOpen(false)

    setSearch('')
    setSource('all')
    setStatus('all')

    void startProcessing(
      repository.repository_id
    )

  }


  // ==========================================
  // Open import dialog
  // ==========================================

  const handleImportOpen = () => {

    if (actionsDisabled) {
      return
    }

    resetPipeline()

    setImportOpen(true)

  }


  // ==========================================
  // Remove project
  // ==========================================

  const handleRemoveProject = async () => {

    if (
      !projectToRemove ||
      isDeleting ||
      isProcessing ||
      importOpen
    ) {
      return
    }

    const repositoryId =
      projectToRemove.repository_id

    setIsDeleting(true)

    try {

      await deleteRepository(repositoryId)

      if (activeRepositoryId === repositoryId) {

        selectRepository(null)

      }

      resetPipeline()

      setProjectToRemove(null)

      toast.success(
        'Project removed successfully.'
      )

      await refreshRepositories()

    } catch (error) {

      toast.error(
        getErrorMessage(error)
      )

    } finally {

      setIsDeleting(false)

    }

  }


  // ==========================================
  // Page UI
  // ==========================================

  return (

    <div className="min-h-full p-4 sm:p-6 lg:p-8">

      <div className="mx-auto max-w-7xl space-y-6">


        {/* Page header */}

        <PageHeader
          title="My Projects"
          description="Add, explore and manage your coding projects."
          icon={FolderGit2}
          actions={

            <div className="flex flex-wrap items-center gap-2">

              <Button
                variant="secondary"
                size="icon"
                icon={RefreshCw}
                loading={loading}
                disabled={actionsDisabled || loading}
                aria-label="Refresh projects"
                onClick={() => refreshRepositories()}
              />

              <Button
                icon={Plus}
                disabled={actionsDisabled}
                onClick={handleImportOpen}
              >

                Add project

              </Button>

            </div>

          }
        />


        {/* Beginner-friendly introduction */}

        {!repositories.length && !loading && !error && (

          <div className="rounded-2xl border border-brand/20 bg-brand/5 p-5">

            <h2 className="text-base font-semibold">

              Start exploring your code

            </h2>

            <p className="mt-2 text-sm leading-relaxed text-secondary-text">

              Add a project using a GitHub link or ZIP file.
              CodebaseMind will prepare your code so you can
              ask questions, learn how it works and fix errors.

            </p>

          </div>

        )}


        {/* Project statistics */}

        <div className="grid grid-cols-2 gap-3 xl:grid-cols-4">

          {statCards.map(item => {

            const Icon = item.icon

            return (

              <Card
                key={item.label}
                className="p-4"
              >

                <div className="flex items-center gap-3">

                  <div className={`rounded-xl bg-workspace p-2.5 ${item.color}`}>

                    <Icon size={20} />

                  </div>

                  <div className="min-w-0">

                    <p className="text-2xl font-semibold">

                      {loading && !initialized
                        ? '—'
                        : item.value}

                    </p>

                    <p className="mt-1 text-xs text-secondary-text">

                      {item.label}

                    </p>

                  </div>

                </div>

              </Card>

            )

          })}

        </div>


        {/* Project listing errors */}

        {error && (

          <Alert
            variant="danger"
            title="Unable to load projects"
          >

            {error}

          </Alert>

        )}


        {/* Backend warnings */}

        {warnings.length > 0 && (

          <details className="rounded-xl border border-divider bg-panel p-4">

            <summary className="cursor-pointer text-sm text-warning">

              Some projects need attention

            </summary>

            <div className="mt-3 space-y-2 text-xs text-secondary-text">

              {warnings.map((warning, index) => (

                <p key={index}>

                  {warning}

                </p>

              ))}

            </div>

          </details>

        )}


        {/* Project preparation */}

        {processing.pipeline.status !== 'idle' && (

          <div className="space-y-3">

            <RepositoryProcessing
              processing={processing}
              onContinue={() => {

                if (processing.repository) {

                  handleOpen(processing.repository)

                }

              }}
            />


            {!isProcessing && (

              <Button
                variant="ghost"
                size="sm"
                disabled={actionsDisabled}
                onClick={resetPipeline}
              >

                Hide preparation details

              </Button>

            )}

          </div>

        )}


        {/* Search and filters */}

        {repositories.length > 0 && (

          <RepositoryFilters
            search={search}
            setSearch={setSearch}
            source={source}
            setSource={setSource}
            status={status}
            setStatus={setStatus}
            resultCount={filteredRepositories.length}
          />

        )}


        {/* Project listing */}

        {loading && !initialized ? (

          <div className="grid gap-4 md:grid-cols-2 2xl:grid-cols-3">

            {[1, 2, 3].map(item => (

              <Skeleton
                key={item}
                className="h-72 rounded-2xl"
              />

            ))}

          </div>

        ) : !repositories.length ? (

          <Card>

            <EmptyState
              icon={FolderGit2}
              title={
                error
                  ? 'Projects unavailable'
                  : 'Add your first project'
              }
              description={
                error
                  ? 'Refresh the page when the backend is available.'
                  : 'Connect a GitHub project or upload a ZIP file to start learning.'
              }
              actionLabel={
                actionsDisabled
                  ? undefined
                  : error
                    ? 'Refresh projects'
                    : 'Add project'
              }
              onAction={
                error
                  ? () => refreshRepositories()
                  : handleImportOpen
              }
            />

          </Card>

        ) : !filteredRepositories.length ? (

          <Card>

            <EmptyState
              icon={Search}
              title="No matching projects"
              description="Try a different search or change your filters."
              actionLabel="Clear filters"
              onAction={() => {

                setSearch('')
                setSource('all')
                setStatus('all')

              }}
            />

          </Card>

        ) : (

          <section>

            <div className="mb-4 flex items-center justify-between">

              <h2 className="text-lg font-semibold">

                Your projects

              </h2>

              <span className="text-xs text-muted-text">

                {filteredRepositories.length} projects

              </span>

            </div>


            <div className="grid items-stretch gap-4 md:grid-cols-2 2xl:grid-cols-3">

              {filteredRepositories.map(repository => (

                <div
                  key={repository.repository_id}
                  className="flex min-w-0 flex-col gap-2"
                >

                  <div className="flex-1">

                    <RepositoryCard
                      repository={repository}
                      active={
                        repository.repository_id ===
                        activeRepositoryId
                      }
                      disabled={actionsDisabled}
                      onSelect={handleSelect}
                      onProcess={handleProcess}
                      onOpen={handleOpen}
                    />

                  </div>


                  {/* Remove project button */}

                  <Button
                    variant="ghost"
                    size="sm"
                    icon={Trash2}
                    className="w-full text-danger hover:bg-danger/10"
                    disabled={
                      actionsDisabled || loading
                    }
                    onClick={() =>
                      setProjectToRemove(repository)
                    }
                  >

                    Remove project

                  </Button>

                </div>

              ))}

            </div>

          </section>

        )}

      </div>


      {/* Add project dialog */}

      <RepositoryImportModal
        open={importOpen}
        onClose={() => setImportOpen(false)}
        onImported={handleImported}
      />


      {/* Remove project confirmation dialog */}

      <Modal
        open={Boolean(projectToRemove)}
        title="Remove project?"
        onClose={() => {

          if (!isDeleting) {

            setProjectToRemove(null)

          }

        }}
        footer={

          <div className="flex flex-wrap justify-end gap-2">

            <Button
              variant="secondary"
              disabled={isDeleting}
              onClick={() => setProjectToRemove(null)}
            >

              Cancel

            </Button>

            <Button
              variant="danger"
              icon={Trash2}
              loading={isDeleting}
              disabled={isDeleting || isProcessing}
              onClick={handleRemoveProject}
            >

              {isDeleting
                ? 'Removing...'
                : 'Remove project'}

            </Button>

          </div>

        }
      >

        <div className="space-y-4">

          <div className="flex items-center gap-3 rounded-xl border border-danger/20 bg-danger/5 p-4">

            <div className="shrink-0 rounded-xl bg-danger/10 p-3 text-danger">

              <Trash2 size={24} />

            </div>

            <div className="min-w-0">

              <p className="break-words text-sm font-semibold">

                {projectToRemove?.repository_name}

              </p>

              <p className="mt-1 text-xs text-secondary-text">

                Project selected for removal

              </p>

            </div>

          </div>


          <p className="text-sm leading-relaxed text-secondary-text">

            Are you sure you want to remove this project
            from CodebaseMind?

          </p>


          <Alert
            variant="warning"
            title="This cannot be undone"
          >

            Removing this project will delete its imported
            copy and saved analysis from CodebaseMind.

            Your original GitHub repository or ZIP file
            will not be affected.

          </Alert>

        </div>

      </Modal>

    </div>

  )

}