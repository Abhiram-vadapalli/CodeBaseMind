
import {
  useState,
  useRef,
  useEffect,
} from 'react'

import {
  CloudUpload,
  FileArchive,
  Upload,
  ShieldCheck,
  CircleCheck,
  RefreshCw,
  X,
} from 'lucide-react'

import { motion } from 'framer-motion'

import { toast } from 'sonner'

import {
  uploadZipWithProgress,
} from '../../api/repositoryApi'

import {
  validateZipFile,
  formatFileSize,
} from '../../utils/repositoryValidation'

import {
  getErrorMessage,
  isRequestCancelled,
} from '../../utils/apiError'

import useRepository from '../../hooks/useRepository'

import {
  Card,
  Button,
  Badge,
  Alert,
  Spinner,
} from '../ui'


export default function ZipUpload({
  onImported,
}) {

  const {
    refreshRepositories,
    refreshRepositoryStatus,
    selectRepository,
  } = useRepository()


  // ---------------------------------------------
  // Upload state
  // ---------------------------------------------

  const [selectedFile, setSelectedFile] =
    useState(null)

  const [dragging, setDragging] =
    useState(false)

  const [loading, setLoading] =
    useState(false)

  const [syncing, setSyncing] =
    useState(false)

  const [progress, setProgress] =
    useState(null)

  const [stage, setStage] =
    useState('idle')

  const [error, setError] =
    useState('')

  const [syncWarning, setSyncWarning] =
    useState('')

  const [importedRepository, setImportedRepository] =
    useState(null)


  const fileInputRef = useRef(null)

  const controllerRef = useRef(null)

  const busyRef = useRef(false)

  const mountedRef = useRef(false)

  const dragCounterRef = useRef(0)


  useEffect(() => {

    mountedRef.current = true

    return () => {

      mountedRef.current = false

      controllerRef.current?.abort()

    }

  }, [])


  const locked =
    loading ||
    syncing ||
    Boolean(importedRepository)


  // ---------------------------------------------
  // Validate and select a file
  // ---------------------------------------------

  const handleFileSelection = (files) => {

    if (
      busyRef.current ||
      importedRepository
    ) {
      return
    }

    setError('')

    setProgress(null)

    setStage('idle')

    if (!files?.length) {
      return
    }

    if (files.length !== 1) {

      setSelectedFile(null)

      setError(
        'Please select only one ZIP archive at a time.'
      )

      return

    }

    const file = files[0]

    const validation =
      validateZipFile(file)

    if (!validation.valid) {

      setSelectedFile(null)

      setError(validation.error)

      return

    }

    setSelectedFile(file)

  }


  const handleInputChange = (event) => {

    handleFileSelection(
      event.target.files
    )

    // Allow selecting the same file again.

    event.target.value = ''

  }


  // ---------------------------------------------
  // Drag-and-drop handlers
  // ---------------------------------------------

  const handleDragEnter = (event) => {

    event.preventDefault()

    event.stopPropagation()

    if (locked) {
      return
    }

    dragCounterRef.current += 1

    setDragging(true)

  }


  const handleDragOver = (event) => {

    event.preventDefault()

    event.stopPropagation()

    event.dataTransfer.dropEffect =
      locked ? 'none' : 'copy'

  }


  const handleDragLeave = (event) => {

    event.preventDefault()

    event.stopPropagation()

    dragCounterRef.current = Math.max(
      0,
      dragCounterRef.current - 1
    )

    if (dragCounterRef.current === 0) {
      setDragging(false)
    }

  }


  const handleDrop = (event) => {

    event.preventDefault()

    event.stopPropagation()

    dragCounterRef.current = 0

    setDragging(false)

    if (locked) {
      return
    }

    handleFileSelection(
      event.dataTransfer.files
    )

  }


  // ---------------------------------------------
  // Remove selected file
  // ---------------------------------------------

  const handleRemoveFile = () => {

    if (busyRef.current) {
      return
    }

    setSelectedFile(null)

    setProgress(null)

    setError('')

    setStage('idle')

    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }

  }


  // ---------------------------------------------
  // Synchronize repository state
  // ---------------------------------------------

  const synchronizeRepository = async (
    repository
  ) => {

    const repositoryId =
      repository.repository_id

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
        'Uploaded repository could not be selected.'
      )

    }

    return latestRepository

  }


  // ---------------------------------------------
  // Upload ZIP archive
  // ---------------------------------------------

  const handleUpload = async () => {

    if (busyRef.current) {
      return
    }

    setError('')

    setSyncWarning('')

    const validation =
      validateZipFile(selectedFile)

    if (!validation.valid) {

      setError(validation.error)

      return

    }

    busyRef.current = true

    const controller =
      new AbortController()

    controllerRef.current = controller

    setLoading(true)

    setProgress(null)

    setStage('uploading')

    setImportedRepository(null)

    let imported = null

    try {

      const response =
        await uploadZipWithProgress(

          selectedFile,

          {
            signal: controller.signal,

            onUploadProgress: (event) => {

              if (
                !mountedRef.current ||
                controller.signal.aborted
              ) {
                return
              }

              if (
                event.total &&
                event.total > 0
              ) {

                const percentage =
                  Math.min(
                    100,
                    Math.round(
                      (event.loaded / event.total) * 100
                    )
                  )

                setProgress(percentage)

                if (event.loaded >= event.total) {

                  setStage('extracting')

                }

              }

            },
          }

        )

      if (!mountedRef.current) {
        return
      }

      imported = response.repository

      setImportedRepository(imported)

      setProgress(100)

      setStage('synchronizing')


      // Preserve successful upload even if
      // repository synchronization fails.

      try {

        const synchronized =
          await synchronizeRepository(
            imported
          )

        if (!mountedRef.current) {
          return
        }

        if (synchronized) {

          imported = synchronized

          setImportedRepository(
            synchronized
          )

        }

      } catch (syncError) {

        if (!mountedRef.current) {
          return
        }

        setSyncWarning(
          'ZIP uploaded successfully, but workspace synchronization failed. ' +
          getErrorMessage(syncError)
        )

      }

      setStage('completed')

      toast.success(
        'ZIP repository uploaded successfully.'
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
          'Stopped waiting for the upload. The backend may still finish processing. Refresh repositories before retrying.'
        )

        toast.info(
          'Upload request cancelled.'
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


    if (
      imported &&
      mountedRef.current &&
      typeof onImported === 'function'
    ) {

      onImported(imported)

    }

  }


  // ---------------------------------------------
  // Cancel frontend upload request
  // ---------------------------------------------

  const handleCancel = () => {

    if (
      stage === 'uploading' ||
      stage === 'extracting'
    ) {

      controllerRef.current?.abort()

    }

  }


  // ---------------------------------------------
  // Retry workspace synchronization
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
  // Reset upload component
  // ---------------------------------------------

  const handleReset = () => {

    if (busyRef.current) {
      return
    }

    setSelectedFile(null)

    setImportedRepository(null)

    setProgress(null)

    setStage('idle')

    setError('')

    setSyncWarning('')

    setDragging(false)

    dragCounterRef.current = 0

    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }

  }


  const stageMessages = {

    uploading:
      'Uploading ZIP archive...',

    extracting:
      'Waiting for backend extraction...',

    synchronizing:
      'Synchronizing workspace...',

  }


  return (

    <Card className="overflow-hidden">


      {/* Component header */}

      <div className="mb-6 flex items-start gap-4">

        <div className="flex size-12 shrink-0 items-center justify-center rounded-2xl border border-brand/30 bg-brand/15 text-lavender">

          <FileArchive size={24} />

        </div>

        <div>

          <h2 className="text-lg font-semibold">

            Upload repository

          </h2>

          <p className="mt-1 text-sm leading-relaxed text-secondary-text">

            Import your local codebase as a ZIP archive.

          </p>

        </div>

      </div>


      {/* Hidden file input */}

      <input

        ref={fileInputRef}

        type="file"

        accept=".zip,application/zip,application/x-zip-compressed"

        onChange={handleInputChange}

        disabled={locked}

        className="hidden"

        aria-label="Select ZIP repository"

      />


      <div className="space-y-5">


        {/* Drag-and-drop area */}

        {!selectedFile &&
          !importedRepository && (

            <motion.div

              onDragEnter={handleDragEnter}

              onDragOver={handleDragOver}

              onDragLeave={handleDragLeave}

              onDrop={handleDrop}

              animate={{
                scale: dragging ? 1.01 : 1,
              }}

              className={`rounded-2xl border-2 border-dashed p-8 text-center transition-colors ${
                dragging
                  ? 'border-brand bg-brand/15'
                  : 'border-divider bg-void hover:border-brand/50'
              }`}

            >

              <div className="mx-auto mb-4 flex size-16 items-center justify-center rounded-2xl bg-brand/10 text-lavender">

                <CloudUpload size={32} />

              </div>


              <h3 className="font-semibold">

                {dragging
                  ? 'Drop your ZIP archive here'
                  : 'Drag and drop your ZIP file here'}

              </h3>


              <p className="mt-2 text-sm text-muted-text">

                or browse files from your computer

              </p>


              <Button

                variant="outline"

                icon={Upload}

                disabled={locked}

                className="mt-5"

                onClick={() =>
                  fileInputRef.current?.click()
                }

              >

                Browse files

              </Button>


              <p className="mt-4 text-xs text-muted-text">

                ZIP archives only · Maximum 50 MB

              </p>

            </motion.div>

          )}


        {/* Selected file information */}

        {selectedFile && (

          <motion.div

            initial={{
              opacity: 0,
              y: 6,
            }}

            animate={{
              opacity: 1,
              y: 0,
            }}

            className="flex items-center gap-3 rounded-xl border border-divider bg-void p-4"

          >

            <div className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-brand/10 text-lavender">

              <FileArchive size={23} />

            </div>


            <div className="min-w-0 flex-1">

              <p

                title={selectedFile.name}

                className="truncate text-sm font-medium"

              >

                {selectedFile.name}

              </p>


              <p className="mt-1 text-xs text-muted-text">

                {formatFileSize(selectedFile.size)}

                {' · ZIP archive'}

              </p>

            </div>


            {!importedRepository && (

              <Button

                variant="ghost"

                size="icon"

                icon={X}

                disabled={loading || syncing}

                onClick={handleRemoveFile}

                aria-label="Remove selected file"

              />

            )}


            {importedRepository && (

              <CircleCheck

                size={21}

                className="shrink-0 text-success"

              />

            )}

          </motion.div>

        )}


        {/* Security information */}

        <div className="flex items-start gap-2">

          <ShieldCheck

            size={18}

            className="mt-0.5 shrink-0 text-lavender"

          />


          <p className="text-xs leading-relaxed text-muted-text">

            Archives are validated and extracted by the backend.
            Uploaded source code is not executed.

          </p>

        </div>


        {/* Error state */}

        {error && (

          <Alert

            variant={
              stage === 'cancelled'
                ? 'warning'
                : 'danger'
            }

            title={
              stage === 'cancelled'
                ? 'Upload cancelled'
                : 'Upload error'
            }

          >

            {error}

          </Alert>

        )}


        {/* Upload progress */}

        {loading && (

          <div

            role="status"

            className="space-y-4 rounded-xl border border-brand/20 bg-brand/5 p-4"

          >

            <Spinner

              size={22}

              message={
                stageMessages[stage] ||
                'Processing...'
              }

            />


            {progress !== null && (

              <>

                <div className="flex items-center justify-between text-xs">

                  <span className="text-secondary-text">

                    File transfer

                  </span>

                  <span className="font-medium text-lavender">

                    {progress}%

                  </span>

                </div>


                <div

                  role="progressbar"

                  aria-label="File transfer progress"

                  aria-valuemin={0}

                  aria-valuemax={100}

                  aria-valuenow={progress}

                  className="h-2 overflow-hidden rounded-full bg-elevated"

                >

                  <motion.div

                    initial={{
                      width: 0,
                    }}

                    animate={{
                      width: `${progress}%`,
                    }}

                    className="h-full rounded-full bg-brand"

                  />

                </div>

              </>

            )}


            {progress === null && (

              <div className="h-2 overflow-hidden rounded-full bg-elevated">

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

            )}


            <p className="text-xs leading-relaxed text-muted-text">

              {stage === 'extracting'
                ? 'File transfer finished. Waiting for the backend to validate and extract the archive.'
                : stage === 'synchronizing'
                  ? 'Refreshing repository information and active selection.'
                  : 'Transferring your ZIP archive to the backend.'}

            </p>

          </div>

        )}


        {/* Upload button */}

        {!importedRepository && (

          <Button

            icon={Upload}

            loading={loading}

            disabled={!selectedFile || syncing}

            onClick={handleUpload}

            className="w-full"

          >

            {loading
              ? 'Uploading repository'
              : 'Upload repository'}

          </Button>

        )}


        {/* Cancellation */}

        {loading &&
          (
            stage === 'uploading' ||
            stage === 'extracting'
          ) && (

            <Button

              variant="outline"

              icon={X}

              className="w-full"

              onClick={handleCancel}

            >

              Cancel request

            </Button>

          )}


        {/* Successful upload */}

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

              className="space-y-4 border-t border-divider pt-5"

            >

              <Alert

                variant="success"

                title="Repository uploaded successfully"

              >

                Your ZIP archive has been extracted and saved.

              </Alert>


              <div className="rounded-xl border border-divider bg-void p-4">

                <div className="flex items-start justify-between gap-3">

                  <h3 className="min-w-0 break-words text-sm font-semibold">

                    {importedRepository.repository_name ||
                      selectedFile?.name}

                  </h3>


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

                      Source

                    </p>

                    <p className="mt-1 text-sm font-medium">

                      ZIP archive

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

                Upload another repository

              </Button>

            </motion.div>

          )}

      </div>

    </Card>

  )

}
