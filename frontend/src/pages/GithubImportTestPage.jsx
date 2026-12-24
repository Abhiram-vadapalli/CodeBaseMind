
import {
  GitFork,
  Database,
  FolderGit2,
  CircleCheck,
  RefreshCw,
} from 'lucide-react'

import GithubImport from '../components/repository/GithubImport'

import useRepository from '../hooks/useRepository'

import PageHeader from '../components/common/PageHeader'

import {
  Card,
  Badge,
  Button,
  Alert,
  EmptyState,
} from '../components/ui'


export default function GithubImportTestPage() {

  const {
    repositories,
    activeRepository,
    activeRepositoryId,
    repositoryStats,
    refreshRepositories,
    loading,
    error,
  } = useRepository()


  return (

    <div className="ambient-background min-h-screen p-5 lg:p-10">

      <div className="mx-auto max-w-6xl">

        <PageHeader

          title="GitHub Repository Import"

          description="Import a public repository and verify workspace synchronization."

          eyebrow="Phase 15.4.5"

          icon={GitFork}

          actions={

            <Badge variant="brand">

              Development diagnostics

            </Badge>

          }

        />


        <div className="grid items-start gap-5 lg:grid-cols-2">


          {/* GitHub import component */}

          <GithubImport />


          {/* Global state diagnostics */}

          <div className="space-y-5">

            <Card>

              <div className="mb-5 flex items-center justify-between gap-3">

                <div className="flex items-center gap-2">

                  <Database
                    size={20}
                    className="text-lavender"
                  />

                  <h2 className="font-semibold">

                    Workspace state

                  </h2>

                </div>

                <Button

                  variant="ghost"

                  size="icon"

                  icon={RefreshCw}

                  loading={loading}

                  onClick={refreshRepositories}

                  aria-label="Refresh repositories"

                />

              </div>


              <div className="grid grid-cols-2 gap-4">

                <div className="rounded-xl border border-divider bg-void p-4">

                  <p className="text-xs text-muted-text">

                    Total repositories

                  </p>

                  <p className="mt-2 text-2xl font-semibold text-lavender">

                    {repositoryStats.total}

                  </p>

                </div>


                <div className="rounded-xl border border-divider bg-void p-4">

                  <p className="text-xs text-muted-text">

                    Indexed repositories

                  </p>

                  <p className="mt-2 text-2xl font-semibold text-success">

                    {repositoryStats.indexed}

                  </p>

                </div>

              </div>


              {error && (

                <div className="mt-4">

                  <Alert

                    variant="danger"

                    title="Repository listing failed"

                  >

                    {error}

                  </Alert>

                </div>

              )}


              <div className="mt-5 border-t border-divider pt-5">

                <h3 className="mb-4 text-sm font-medium">

                  Active repository

                </h3>

                {activeRepository ? (

                  <div className="space-y-3">

                    <div className="flex items-center gap-3">

                      <FolderGit2

                        size={22}

                        className="shrink-0 text-lavender"

                      />

                      <div className="min-w-0 flex-1">

                        <p className="truncate text-sm font-semibold">

                          {activeRepository.repository_name ||
                            activeRepository.repository_id}

                        </p>

                        <p className="text-xs text-muted-text">

                          {activeRepository.source}

                          {' · '}

                          {activeRepository.branch ||
                            'No branch'}

                        </p>

                      </div>

                      <Badge

                        variant={
                          activeRepository.is_indexed
                            ? 'success'
                            : 'brand'
                        }

                      >

                        {activeRepository.status}

                      </Badge>

                    </div>


                    <p className="break-all font-mono text-xs text-muted-text">

                      {activeRepositoryId}

                    </p>


                    <div className="flex items-center gap-2 text-xs text-success">

                      <CircleCheck size={16} />

                      Active repository available in global state.

                    </div>

                  </div>

                ) : (

                  <EmptyState

                    icon={FolderGit2}

                    title="No active repository"

                    description="Import a repository to synchronize your workspace."

                  />

                )}

              </div>

            </Card>


            {/* Actual repository list */}

            <Card>

              <h2 className="mb-4 font-semibold">

                Discovered repositories

              </h2>

              <div className="max-h-80 space-y-2 overflow-y-auto">

                {repositories.map((repository) => (

                  <div

                    key={repository.repository_id}

                    className={`flex items-center gap-3 rounded-xl border p-3 ${
                      repository.repository_id ===
                      activeRepositoryId
                        ? 'border-brand/50 bg-brand/5'
                        : 'border-divider bg-void'
                    }`}

                  >

                    <FolderGit2

                      size={18}

                      className="shrink-0 text-lavender"

                    />

                    <div className="min-w-0 flex-1">

                      <p className="truncate text-sm">

                        {repository.repository_name ||
                          repository.repository_id}

                      </p>

                      <p className="text-xs text-muted-text">

                        {repository.source}

                        {' · '}

                        {repository.status}

                      </p>

                    </div>

                    {repository.repository_id ===
                      activeRepositoryId && (

                        <CircleCheck

                          size={18}

                          className="shrink-0 text-success"

                        />

                      )}

                  </div>

                ))}

                {!repositories.length && (

                  <p className="text-sm text-muted-text">

                    No repositories available.

                  </p>

                )}

              </div>

            </Card>

          </div>

        </div>

      </div>

    </div>

  )

}
