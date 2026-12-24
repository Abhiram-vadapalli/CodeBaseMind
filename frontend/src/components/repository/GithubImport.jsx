
import {
  useState,
  useRef,
  useEffect,
} from 'react'

import {
  GitFork,
  GitBranch,
  Link2,
  ArrowRight,
  ShieldCheck,
  CircleCheck,
  FolderGit2,
  RefreshCw,
  X,
} from 'lucide-react'

import { motion } from 'framer-motion'

import { toast } from 'sonner'

import {
  importGithubRepository,
} from '../../api/repositoryApi'

import {
  validateGithubRepositoryUrl,
  validateGithubBranch,
} from '../../utils/repositoryValidation'

import {
  getErrorMessage,
  isRequestCancelled,
} from '../../utils/apiError'

import useRepository from '../../hooks/useRepository'

import {
  Card,
  Button,
  Input,
  Badge,
  Alert,
  Spinner,
} from '../ui'


export default function GithubImport({
  onImported,
}) {

  const {
    refreshRepositoryStatus,
    refreshRepositories,
    selectRepository,
  } = useRepository()


  // ---------------------------------------------
  // Form state
  // ---------------------------------------------

  const [repositoryUrl, setRepositoryUrl] =
    useState('')

  const [branch, setBranch] =
    useState('')

  const [submitted, setSubmitted] =
    useState(false)

  const [loading, setLoading] =
    useState(false)

  const [syncing, setSyncing] =
    useState(false)

  const [stage, setStage] =
    useState('idle')

  const [error, setError] =
    useState('')

  const [syncWarning, setSyncWarning] =
    useState('')

  const [importedRepository, setImportedRepository] =
    useState(null)


  const controllerRef = useRef(null)

  const busyRef = useRef(false)

  const mountedRef = useRef(false)


  useEffect(() => {

    mountedRef.current = true

    return () => {

      mountedRef.current = false

      controllerRef.current?.abort()

    }

  }, [])


  // ---------------------------------------------
  // Input validation
  // ---------------------------------------------

  const urlValidation =
    validateGithubRepositoryUrl(
      repositoryUrl
    )

  const branchValidation =
    validateGithubBranch(branch)


  // ---------------------------------------------
  // Synchronize imported repository
  // ---------------------------------------------

  const synchronizeRepository = async (
    repository
  ) => {

    const repositoryId =
      repository.repository_id

    // Refresh the full repository list first.
    // This also prevents an older listing from
    // overwriting the newly imported repository.

    await refreshRepositories()

    if (!mountedRef.current) {
      return null
    }

    const latestRepository =
      await refreshRepositoryStatus(
        repositoryId
      )

    if (!mountedRef.current) {
      return null
    }

    if (!latestRepository) {

      throw new Error(
        'Repository status could not be synchronized.'
      )

    }

    const selected =
      selectRepository(repositoryId)

    if (!selected) {

      throw new Error(
        'Repository was imported but could not be selected.'
      )

    }

    return latestRepository

  }


  // ---------------------------------------------
  // Import repository
  // ---------------------------------------------

  const handleImport = async (event) => {

    event.preventDefault()

    if (busyRef.current) {
      return
    }

    setSubmitted(true)

    setError('')

    setSyncWarning('')

    if (
      !urlValidation.valid ||
      !branchValidation.valid
    ) {
      return
    }

    busyRef.current = true

    const controller =
      new AbortController()

    controllerRef.current = controller

    setLoading(true)

    setStage('importing')

    setImportedRepository(null)

    let imported = null

    try {

      const response =
        await importGithubRepository(

          urlValidation.normalizedUrl,

          branchValidation.branch,

          {
            signal: controller.signal,
          }

        )

      if (!mountedRef.current) {
        return
      }

      imported = response.repository

      // Preserve the successful import even if
      // subsequent state synchronization fails.

      setImportedRepository(imported)

      setStage('synchronizing')

      try {

        const synchronized =
          await synchronizeRepository(imported)

        if (!mountedRef.current) {
          return
        }

        if (!synchronized) {
          return
        }

        imported = synchronized

        setImportedRepository(synchronized)

      } catch (syncError) {

        if (!mountedRef.current) {
          return
        }

        setSyncWarning(
          'Repository imported successfully, but workspace synchronization failed. ' +
          getErrorMessage(syncError)
        )

      }

      setStage('completed')

      toast.success(
        'GitHub repository imported successfully.'
      )

    } catch (requestError) {

      if (!mountedRef.current) {
        return
      }

      if (
        controller.signal.aborted ||
        isRequestCancelled(requestError)
      ) {

        setStage('cancelled')

        setError(
          'Stopped waiting for the import. The backend may still finish processing. Refresh repositories before trying again.'
        )

        toast.info(
          'Import request cancelled.'
        )

      } else {

        const message =
          getErrorMessage(requestError)

        setStage('failed')

        setError(message)

        toast.error(message)

      }

    } finally {

      busyRef.current = false

      if (mountedRef.current) {
        setLoading(false)
      }

    }

    // Notify the parent only after the import
    // operation has finished.

    if (
      imported &&
      mountedRef.current &&
      typeof onImported === 'function'
    ) {
      onImported(imported)
    }

  }


  // ---------------------------------------------
  // Retry synchronization without re-importing
  // ---------------------------------------------

  const handleRetrySync = async () => {

    if (
      !importedRepository ||
      busyRef.current
    ) {
      return
    }

    busyRef.current = true

    setSyncing(true)

    setSyncWarning('')

    try {

      const repository =
        await synchronizeRepository(
          importedRepository
        )

      if (
        repository &&
        mountedRef.current
      ) {

        setImportedRepository(repository)

        toast.success(
          'Repository synchronized successfully.'
        )

      }

    } catch (requestError) {

      if (mountedRef.current) {

        setSyncWarning(
          getErrorMessage(requestError)
        )

      }

    } finally {

      busyRef.current = false

      if (mountedRef.current) {
        setSyncing(false)
      }

    }

  }


  // ---------------------------------------------
  // Cancel frontend request
  // ---------------------------------------------

  const handleCancel = () => {

    if (stage === 'importing') {
      controllerRef.current?.abort()
    }

  }


  // ---------------------------------------------
  // Reset form
  // ---------------------------------------------

  const handleReset = () => {

    if (busyRef.current) {
      return
    }

    setRepositoryUrl('')

    setBranch('')

    setSubmitted(false)

    setImportedRepository(null)

    setError('')

    setSyncWarning('')

    setStage('idle')

  }


  return (

    <Card className="overflow-hidden">

      {/* Component header */}

      <div className="mb-6 flex items-start gap-4">

        <div className="flex size-12 shrink-0 items-center justify-center rounded-2xl border border-brand/30 bg-brand/15 text-lavender">

          <GitFork size={24} />

        </div>

        <div>

          <h2 className="text-lg font-semibold">

            Import from GitHub

          </h2>

          <p className="mt-1 text-sm leading-relaxed text-secondary-text">

            Connect a public GitHub repository to your intelligence workspace.

          </p>

        </div>

      </div>


      {/* Import form */}

      <form
        onSubmit={handleImport}
        noValidate
        className="space-y-5"
      >

        <div>

          <Input

            label="Repository URL"

            icon={Link2}

            type="url"

            placeholder="https://github.com/owner/repository"

            value={repositoryUrl}

            disabled={
              loading ||
              syncing ||
              Boolean(importedRepository)
            }

            error={
              submitted && !urlValidation.valid
                ? urlValidation.error
                : undefined
            }

            onChange={(event) => {

              setRepositoryUrl(
                event.target.value
              )

              setError('')

            }}

          />


          {repositoryUrl &&
            urlValidation.valid && (

              <motion.div

                initial={{
                  opacity: 0,
                  y: -4,
                }}

                animate={{
                  opacity: 1,
                  y: 0,
                }}

                className="mt-2 flex items-center gap-2 text-xs text-success"

              >

                <CircleCheck size={14} />

                Valid GitHub repository URL

              </motion.div>

            )}

        </div>


        <div>

          <Input

            label="Branch (optional)"

            icon={GitBranch}

            placeholder="Default branch"

            value={branch}

            disabled={
              loading ||
              syncing ||
              Boolean(importedRepository)
            }

            error={
              submitted && !branchValidation.valid
                ? branchValidation.error
                : undefined
            }

            onChange={(event) => {

              setBranch(
                event.target.value
              )

              setError('')

            }}

          />

          <p className="mt-2 text-xs leading-relaxed text-muted-text">

            Leave empty to automatically detect the repository's default branch.

          </p>

        </div>


        {/* Repository preview */}

        {urlValidation.valid &&
          !importedRepository && (

            <div className="flex items-center gap-3 rounded-xl border border-divider bg-void p-3">

              <FolderGit2
                size={20}
                className="shrink-0 text-lavender"
              />

              <div className="min-w-0 flex-1">

                <p className="truncate text-sm font-medium">

                  {urlValidation.repository}

                </p>

                <p className="truncate text-xs text-muted-text">

                  {urlValidation.owner}

                </p>

              </div>

              <Badge variant="brand">

                GitHub

              </Badge>

            </div>

          )}


        {/* Import restrictions */}

        <div className="flex items-start gap-2 border-t border-divider pt-4">

          <ShieldCheck
            size={17}
            className="mt-0.5 shrink-0 text-lavender"
          />

          <p className="text-xs leading-relaxed text-muted-text">

            Public repositories only. Maximum compressed archive size: 50 MB.

          </p>

        </div>


        {/* Error message */}

        {error && (

          <Alert

            variant={
              stage === 'cancelled'
                ? 'warning'
                : 'danger'
            }

            title={
              stage === 'cancelled'
                ? 'Import cancelled'
                : 'Import failed'
            }

          >

            {error}

          </Alert>

        )}


        {/* Loading state */}

        {loading && (

          <div

            role="status"

            className="space-y-3 rounded-xl border border-brand/20 bg-brand/5 p-4"

          >

            <Spinner

              size={22}

              message={
                stage === 'synchronizing'
                  ? 'Synchronizing workspace...'
                  : 'Importing GitHub repository...'
              }

            />

            <div className="h-1.5 overflow-hidden rounded-full bg-elevated">

              <motion.div

                className="h-full w-1/3 rounded-full bg-brand"

                animate={{
                  x: ['-100%', '300%'],
                }}

                transition={{
                  duration: 1.5,
                  repeat: Infinity,
                  ease: 'linear',
                }}

              />

            </div>

            <p className="text-xs leading-relaxed text-muted-text">

              {stage === 'synchronizing'
                ? 'Refreshing repository information and active selection.'
                : 'The backend is downloading and securely extracting the repository.'}

            </p>

          </div>

        )}


        {/* Import actions */}

        {!importedRepository && (

          <Button

            type="submit"

            loading={loading}

            disabled={syncing}

            icon={ArrowRight}

            className="w-full"

          >

            {loading
              ? 'Importing repository'
              : 'Import repository'}

          </Button>

        )}


        {loading &&
          stage === 'importing' && (

            <Button

              type="button"

              variant="outline"

              icon={X}

              className="w-full"

              onClick={handleCancel}

            >

              Cancel request

            </Button>

          )}

      </form>


      {/* Successful import result */}

      {importedRepository &&
        !loading && (

          <motion.div

            initial={{
              opacity: 0,
              y: 8,
            }}

            animate={{
              opacity: 1,
              y: 0,
            }}

            className="mt-6 space-y-4 border-t border-divider pt-5"

          >

            <Alert

              variant="success"

              title="Repository imported successfully"

            >

              Your repository has been downloaded and extracted.

            </Alert>


            <div className="rounded-xl border border-divider bg-void p-4">

              <div className="flex items-start justify-between gap-3">

                <div className="min-w-0">

                  <h3 className="break-words text-sm font-semibold">

                    {importedRepository.repository_name ||
                      urlValidation.repository}

                  </h3>

                  <p className="mt-1 text-xs text-muted-text">

                    {importedRepository.github_owner ||
                      urlValidation.owner}

                  </p>

                </div>

                <Badge

                  variant={
                    importedRepository.is_indexed
                      ? 'success'
                      : 'brand'
                  }

                  dot

                >

                  {importedRepository.status ||
                    'uploaded'}

                </Badge>

              </div>


              <div className="mt-5 grid grid-cols-2 gap-4">

                <div>

                  <p className="text-xs text-muted-text">

                    Branch

                  </p>

                  <p className="mt-1 break-all text-sm font-medium">

                    {importedRepository.branch ||
                      'Unknown'}

                  </p>

                </div>


                <div>

                  <p className="text-xs text-muted-text">

                    Extracted files

                  </p>

                  <p className="mt-1 text-sm font-medium">

                    {importedRepository.total_files ??
                      importedRepository.file_count ??
                      'Unknown'}

                  </p>

                </div>

              </div>


              <div className="mt-4 border-t border-divider pt-3">

                <p className="text-xs text-muted-text">

                  Repository ID

                </p>

                <p className="mt-1 break-all font-mono text-xs text-lavender">

                  {importedRepository.repository_id}

                </p>

              </div>

            </div>


            {syncWarning && (

              <>

                <Alert

                  variant="warning"

                  title="Workspace synchronization required"

                >

                  {syncWarning}

                </Alert>

                <Button

                  variant="secondary"

                  icon={RefreshCw}

                  loading={syncing}

                  className="w-full"

                  onClick={handleRetrySync}

                >

                  Retry synchronization

                </Button>

              </>

            )}


            {!importedRepository.ready_for_rag && (

              <p className="text-xs leading-relaxed text-secondary-text">

                Next step: parse the repository and generate embeddings to enable AI-powered analysis.

              </p>

            )}


            <Button

              variant="outline"

              disabled={syncing}

              className="w-full"

              onClick={handleReset}

            >

              Import another repository

            </Button>

          </motion.div>

        )}

    </Card>

  )

}
