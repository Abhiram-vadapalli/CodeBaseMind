
import {
  useState,
  useEffect,
  useRef,
} from 'react'

import {
  Database,
  Server,
  FileCode2,
  RefreshCw,
  CircleCheck,
  CircleAlert,
} from 'lucide-react'

import {
  listRepositories,
  getRepositoryStatus,
  getRepositoryFiles,
} from '../api/repositoryApi'

import {
  getErrorMessage,
  isRequestCancelled,
} from '../utils/apiError'

import {
  Card,
  Button,
  Badge,
  Select,
  Alert,
  EmptyState,
} from '../components/ui'

import PageHeader from '../components/common/PageHeader'


export default function RepositoryApiTestPage() {
  const [repositories, setRepositories] =
    useState([])

  const [selectedId, setSelectedId] =
    useState('')

  const [loading, setLoading] =
    useState(false)

  const [error, setError] =
    useState('')

  const [response, setResponse] =
    useState(null)

  const [operation, setOperation] =
    useState('')

  const [passedTests, setPassedTests] =
    useState([])

  const controllerRef = useRef(null)


  useEffect(() => {
    return () => {
      controllerRef.current?.abort()
    }
  }, [])


  const executeTest = async (
    name,
    callback
  ) => {
    controllerRef.current?.abort()

    const controller =
      new AbortController()

    controllerRef.current = controller

    setLoading(true)
    setError('')
    setResponse(null)
    setOperation(name)

    try {
      const result = await callback(
        controller.signal
      )

      if (controller.signal.aborted) {
        return
      }

      setResponse(result)

      setPassedTests((previous) =>
        previous.includes(name)
          ? previous
          : [...previous, name]
      )

    } catch (requestError) {
      if (
        !isRequestCancelled(requestError) &&
        !controller.signal.aborted
      ) {
        setError(
          getErrorMessage(requestError)
        )
      }

    } finally {
      if (
        controllerRef.current === controller
      ) {
        setLoading(false)
      }
    }
  }


  const testRepositoryList = () => {
    executeTest(
      'Repository listing',
      async (signal) => {
        const data = await listRepositories({
          signal,
        })

        if (!signal.aborted) {
          setRepositories(
            data.repositories
          )

          setSelectedId((previous) =>
            data.repositories.some(
              (item) =>
                item.repository_id === previous
            )
              ? previous
              : data.repositories[0]
                  ?.repository_id || ''
          )
        }

        return data
      }
    )
  }


  const testRepositoryStatus = () => {
    executeTest(
      'Repository status',
      (signal) =>
        getRepositoryStatus(
          selectedId,
          { signal }
        )
    )
  }


  const testRepositoryFiles = () => {
    executeTest(
      'Repository files',
      (signal) =>
        getRepositoryFiles(
          selectedId,
          { signal }
        )
    )
  }


  const testErrorHandling = () => {
    executeTest(
      'API error handling',
      async (signal) => {
        try {
          await getRepositoryStatus(
            'repo_00000000000000000000000000000000',
            { signal }
          )

        } catch (requestError) {
          if (requestError.status === 404) {
            return {
              test_passed: true,
              expected_status: 404,
              received_status:
                requestError.status,
              message:
                requestError.message,
              error_name:
                requestError.name,
            }
          }

          throw requestError
        }

        throw new Error(
          'Expected a 404 response but received a successful response.'
        )
      }
    )
  }


  const cancelRequest = () => {
    controllerRef.current?.abort()
  }


  const testNames = [
    'Repository listing',
    'Repository status',
    'Repository files',
    'API error handling',
  ]


  return (
    <div className="ambient-background min-h-screen p-5 lg:p-10">

      <div className="mx-auto max-w-6xl">

        <PageHeader
          title="Repository API Test"
          description="Verify communication between React and the FastAPI repository services."
          eyebrow="Phase 15.4.3"
          icon={Server}
          actions={
            <Badge variant="brand">
              Development diagnostics
            </Badge>
          }
        />


        {/* Test summary */}

        <div className="mb-6 grid gap-4 sm:grid-cols-2">

          <Card>

            <p className="text-sm text-muted-text">
              Tests passed
            </p>

            <p className="mt-2 text-3xl font-semibold text-success">
              {passedTests.length} / 4
            </p>

            <div className="mt-4 h-2 overflow-hidden rounded-full bg-elevated">

              <div
                className="h-full rounded-full bg-brand transition-all"
                style={{
                  width:
                    `${passedTests.length / 4 * 100}%`,
                }}
              />

            </div>

          </Card>


          <Card>

            <p className="text-sm text-muted-text">
              Repositories discovered
            </p>

            <p className="mt-2 text-3xl font-semibold text-lavender">
              {repositories.length}
            </p>

          </Card>

        </div>


        <div className="grid gap-5 lg:grid-cols-[340px_1fr]">

          {/* Test controls */}

          <Card>

            <h2 className="mb-5 font-semibold">
              API operations
            </h2>

            <div className="space-y-4">

              <Button
                icon={RefreshCw}
                disabled={loading}
                className="w-full"
                onClick={testRepositoryList}
              >
                List repositories
              </Button>


              <Select
                label="Select repository"
                placeholder="Choose a repository"
                value={selectedId}
                disabled={loading}
                onChange={(event) =>
                  setSelectedId(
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


              <Button
                variant="secondary"
                icon={Database}
                disabled={
                  loading || !selectedId
                }
                className="w-full"
                onClick={testRepositoryStatus}
              >
                Get repository status
              </Button>


              <Button
                variant="secondary"
                icon={FileCode2}
                disabled={
                  loading || !selectedId
                }
                className="w-full"
                onClick={testRepositoryFiles}
              >
                Get repository files
              </Button>


              <Button
                variant="outline"
                icon={CircleAlert}
                disabled={loading}
                className="w-full"
                onClick={testErrorHandling}
              >
                Test error handling
              </Button>


              {loading && (
                <Button
                  variant="danger"
                  className="w-full"
                  onClick={cancelRequest}
                >
                  Cancel request
                </Button>
              )}

            </div>


            <div className="mt-6 space-y-3 border-t border-divider pt-5">

              {testNames.map((name) => (

                <div
                  key={name}
                  className="flex items-center gap-2 text-xs"
                >

                  <CircleCheck
                    size={16}
                    className={
                      passedTests.includes(name)
                        ? 'text-success'
                        : 'text-muted-text'
                    }
                  />

                  <span className="flex-1">
                    {name}
                  </span>

                  <span className="text-muted-text">
                    {passedTests.includes(name)
                      ? 'Passed'
                      : 'Pending'}
                  </span>

                </div>

              ))}

            </div>

          </Card>


          {/* API response viewer */}

          <Card className="min-w-0">

            <div className="mb-5 flex flex-wrap items-center justify-between gap-3">

              <h2 className="font-semibold">
                API response
              </h2>

              {operation && (
                <Badge variant="brand">
                  {operation}
                </Badge>
              )}

            </div>


            {loading && (
              <Alert
                variant="info"
                title="Request in progress"
              >
                Waiting for the FastAPI backend.
              </Alert>
            )}


            {error && (
              <Alert
                variant="danger"
                title="Request failed"
              >
                {error}
              </Alert>
            )}


            {response && (
              <pre className="max-h-150 overflow-auto whitespace-pre-wrap break-all rounded-xl border border-divider bg-void p-4 font-mono text-xs leading-relaxed text-success">
                {JSON.stringify(
                  response,
                  null,
                  2
                )}
              </pre>
            )}


            {!loading &&
              !error &&
              !response && (

                <EmptyState
                  icon={Server}
                  title="No response yet"
                  description="Select an API operation to test communication with the backend."
                />

              )}

          </Card>

        </div>

      </div>

    </div>
  )
}
