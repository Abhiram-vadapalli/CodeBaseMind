
import { useState } from 'react'

import {
  Database,
  RefreshCw,
  Layers,
  FolderOpen,
  CircleCheck,
  HardDrive,
} from 'lucide-react'

import useRepository from '../hooks/useRepository'

import {
  getSavedRepositoryId,
} from '../utils/repositoryStorage'

import {
  getErrorMessage,
} from '../utils/apiError'

import {
  Card,
  Button,
  Badge,
  Select,
  Alert,
  Spinner,
  EmptyState,
} from '../components/ui'

import PageHeader from '../components/common/PageHeader'


export default function RepositoryStateTestPage() {

  const {
    repositories,
    activeRepositoryId,
    activeRepository,
    repositoryStats,
    isRepositoryReady,
    loading,
    initialized,
    error,
    warnings,
    selectRepository,
    clearActiveRepository,
    refreshRepositories,
    refreshRepositoryStatus,
  } = useRepository()


  const [refreshingStatus, setRefreshingStatus] =
    useState(false)

  const [statusError, setStatusError] =
    useState(null)


  const handleRefreshStatus = async () => {

    if (!activeRepositoryId) {
      return
    }

    setRefreshingStatus(true)

    setStatusError(null)

    try {

      await refreshRepositoryStatus(
        activeRepositoryId
      )

    } catch (requestError) {

      setStatusError(
        getErrorMessage(requestError)
      )

    } finally {

      setRefreshingStatus(false)

    }

  }


  const stats = [
    {
      label: 'Total repositories',
      value: repositoryStats.total,
      color: 'text-lavender',
      icon: FolderOpen,
    },
    {
      label: 'Indexed repositories',
      value: repositoryStats.indexed,
      color: 'text-success',
      icon: Database,
    },
    {
      label: 'Pending repositories',
      value: repositoryStats.pending,
      color: 'text-warning',
      icon: Layers,
    },
    {
      label: 'Repository errors',
      value: repositoryStats.errors,
      color: 'text-danger',
      icon: HardDrive,
    },
  ]


  return (

    <div className="ambient-background min-h-screen p-5 lg:p-10">

      <div className="mx-auto max-w-6xl">

        <PageHeader

          title="Repository State Test"

          description="Verify global repository state, selection and browser persistence."

          eyebrow="Phase 15.4.4"

          icon={Database}

          actions={

            <Button

              icon={RefreshCw}

              loading={loading}

              disabled={refreshingStatus}

              onClick={refreshRepositories}

            >

              Refresh repositories

            </Button>

          }

        />


        {/* Repository statistics */}

        <div className="mb-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">

          {stats.map(
            ({ label, value, color, icon: Icon }) => (

              <Card key={label}>

                <Icon
                  size={20}
                  className={color}
                />

                <p className="mt-3 text-xs text-muted-text">

                  {label}

                </p>

                <p className={`mt-2 text-3xl font-semibold ${color}`}>

                  {value}

                </p>

              </Card>

            )
          )}

        </div>


        {/* Backend errors */}

        {error && (

          <div className="mb-5">

            <Alert
              variant="danger"
              title="Repository loading failed"
            >

              {error}

            </Alert>

          </div>

        )}


        {/* Backend warnings */}

        {warnings.length > 0 && (

          <div className="mb-5">

            <Alert
              variant="warning"
              title="Repository listing warnings"
            >

              <ul className="list-disc space-y-1 pl-5">

                {warnings.map(
                  (warning, index) => (

                    <li key={index}>
                      {warning}
                    </li>

                  )
                )}

              </ul>

            </Alert>

          </div>

        )}


        {/* Initial loading */}

        {loading && !initialized && (

          <Card className="mb-5">

            <Spinner
              message="Loading repositories..."
            />

          </Card>

        )}


        <div className="grid gap-5 lg:grid-cols-2">


          {/* Repository selection */}

          <Card>

            <h2 className="mb-5 font-semibold">

              Repository selection

            </h2>


            <Select

              label="Active repository"

              placeholder="Select a repository"

              value={activeRepositoryId || ''}

              disabled={
                loading || refreshingStatus
              }

              onChange={(event) =>

                selectRepository(
                  event.target.value
                )

              }

              options={repositories.map(
                (repository) => ({

                  value:
                    repository.repository_id,

                  label:
                    repository.repository_name ||
                    repository.repository_id,

                })
              )}

            />


            <div className="mt-4 flex flex-wrap gap-3">

              <Button

                variant="secondary"

                icon={RefreshCw}

                loading={refreshingStatus}

                disabled={
                  loading || !activeRepositoryId
                }

                onClick={handleRefreshStatus}

              >

                Refresh status

              </Button>


              <Button

                variant="outline"

                disabled={
                  loading || refreshingStatus
                }

                onClick={clearActiveRepository}

              >

                Clear selection

              </Button>

            </div>


            {statusError && (

              <div className="mt-4">

                <Alert
                  variant="danger"
                  title="Status refresh failed"
                >

                  {statusError}

                </Alert>

              </div>

            )}


            <div className="mt-6 border-t border-divider pt-5">

              {activeRepository ? (

                <div className="space-y-4">

                  <div className="flex items-center justify-between gap-3">

                    <h3 className="font-semibold">

                      {activeRepository.repository_name}

                    </h3>

                    <Badge

                      variant={
                        isRepositoryReady
                          ? 'success'
                          : 'warning'
                      }

                      dot

                    >

                      {activeRepository.status}

                    </Badge>

                  </div>


                  <div className="grid grid-cols-2 gap-4 text-sm">

                    <div>

                      <p className="text-muted-text">
                        Source
                      </p>

                      <p className="mt-1">
                        {activeRepository.source}
                      </p>

                    </div>

                    <div>

                      <p className="text-muted-text">
                        Branch
                      </p>

                      <p className="mt-1">

                        {activeRepository.branch ||
                          'Not applicable'}

                      </p>

                    </div>

                    <div>

                      <p className="text-muted-text">
                        Files
                      </p>

                      <p className="mt-1">

                        {activeRepository.total_files}

                      </p>

                    </div>

                    <div>

                      <p className="text-muted-text">
                        Code chunks
                      </p>

                      <p className="mt-1">

                        {activeRepository.total_chunks}

                      </p>

                    </div>

                  </div>


                  {isRepositoryReady && (

                    <Alert
                      variant="success"
                      title="Ready for RAG"
                    >

                      The selected repository has a verified index.

                    </Alert>

                  )}

                </div>

              ) : (

                <EmptyState

                  icon={FolderOpen}

                  title="No active repository"

                  description="Select a repository to inspect its global state."

                />

              )}

            </div>

          </Card>


          {/* Persistence diagnostics */}

          <Card className="min-w-0">

            <h2 className="mb-5 font-semibold">

              Persistence diagnostics

            </h2>


            <div className="space-y-4">

              <div className="rounded-xl border border-divider bg-void p-4">

                <p className="mb-2 text-xs text-muted-text">

                  Active repository ID

                </p>

                <p className="break-all font-mono text-xs text-lavender">

                  {activeRepositoryId || 'null'}

                </p>

              </div>


              <div className="rounded-xl border border-divider bg-void p-4">

                <p className="mb-2 text-xs text-muted-text">

                  Saved localStorage value

                </p>

                <p className="break-all font-mono text-xs text-lavender">

                  {getSavedRepositoryId() || 'null'}

                </p>

              </div>


              {activeRepositoryId &&
                activeRepository &&
                activeRepositoryId ===
                  getSavedRepositoryId() && (

                  <div className="flex items-center gap-2 text-sm text-success">

                    <CircleCheck size={18} />

                    Repository selection is persisted.

                  </div>

                )}


              <Button

                variant="outline"

                icon={RefreshCw}

                className="w-full"

                disabled={
                  loading || refreshingStatus
                }

                onClick={() =>
                  window.location.reload()
                }

              >

                Reload browser

              </Button>

            </div>


            <h3 className="mb-3 mt-6 text-sm font-medium">

              Current global state

            </h3>


            <pre className="max-h-100 overflow-auto whitespace-pre-wrap break-all rounded-xl border border-divider bg-void p-4 font-mono text-xs leading-relaxed text-success">

              {JSON.stringify(
                {
                  initialized,
                  loading,
                  activeRepositoryId,
                  isRepositoryReady,
                  repositoryStats,
                  activeRepository,
                },
                null,
                2
              )}

            </pre>

          </Card>

        </div>

      </div>

    </div>

  )
}
