import { useState } from 'react'

import { useNavigate } from 'react-router-dom'

import {
  Bug,
  FolderGit2,
  SearchCode,
  Network,
  Sparkles,
  FlaskConical,
  ShieldCheck,
  LoaderCircle,
  AlertTriangle,
  CircleCheck,
  RotateCcw,
  Clock,
  Info,
  ArrowRight,
  FileCode2,
} from 'lucide-react'

import useRepository from '../hooks/useRepository'

import useBugInvestigation from '../hooks/useBugInvestigation'

import BugForm from '../components/bug/BugForm'

import BugResults from '../components/bug/BugResults'

import {
  Card,
  Button,
  Badge,
  Alert,
  EmptyState,
  Skeleton,
} from '../components/ui'


// ----------------------------------------
// Investigation workflow information
// ----------------------------------------

function InvestigationInformation() {

  const steps = [

    {
      icon: Bug,
      title: 'Error interpretation',
      description:
        'Extract error details and useful debugging context.',
    },

    {
      icon: SearchCode,
      title: 'Repository retrieval',
      description:
        'Find relevant source code using semantic and keyword search.',
    },

    {
      icon: Network,
      title: 'Dependency analysis',
      description:
        'Use available dependency information to identify related components.',
    },

    {
      icon: Sparkles,
      title: 'Root-cause investigation',
      description:
        'Generate evidence-based hypotheses and possible code fixes.',
    },

    {
      icon: FlaskConical,
      title: 'Verification strategy',
      description:
        'Recommend debugging steps and tests to validate the suggested fixes.',
    },

  ]


  return (

    <Card className="min-w-0">

      <div className="flex items-center gap-2">

        <Info
          size={18}
          className="text-lavender"
        />

        <h2 className="text-sm font-semibold">
          How investigation works
        </h2>

      </div>


      <div className="mt-5 space-y-5">

        {steps.map((step, index) => {

          const Icon = step.icon

          return (

            <div
              key={step.title}
              className="flex items-start gap-3"
            >

              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-brand/20 bg-brand/10">

                <Icon
                  size={17}
                  className="text-lavender"
                />

              </div>


              <div className="min-w-0">

                <p className="text-xs font-medium">

                  {index + 1}. {step.title}

                </p>

                <p className="mt-1 text-[11px] leading-relaxed text-secondary-text">

                  {step.description}

                </p>

              </div>

            </div>

          )

        })}

      </div>


      <div className="mt-6 flex items-start gap-3 rounded-xl border border-divider bg-void p-3">

        <ShieldCheck
          size={18}
          className="shrink-0 text-success"
        />

        <div>

          <p className="text-xs font-medium">
            Read-only investigation
          </p>

          <p className="mt-1 text-[11px] leading-relaxed text-secondary-text">
            Suggested root causes and fixes must be
            verified by the developer. Repository code
            is not executed during investigation.
          </p>

        </div>

      </div>

    </Card>

  )

}


// ----------------------------------------
// Investigation loading state
// ----------------------------------------

function InvestigationLoading({
  onCancel,
}) {

  return (

    <Card
      className="flex min-h-[280px] flex-col items-center justify-center text-center"
      role="status"
    >

      <div className="flex h-16 w-16 items-center justify-center rounded-2xl border border-brand/20 bg-brand/10">

        <LoaderCircle
          size={34}
          className="animate-spin text-lavender"
        />

      </div>


      <h2 className="mt-5 text-base font-semibold">
        Investigating reported bug
      </h2>


      <p className="mt-2 max-w-md text-xs leading-relaxed text-secondary-text">
        CodebaseMind is retrieving relevant repository
        evidence and generating debugging recommendations.
        This may take a few minutes.
      </p>


      <div className="mt-4 flex flex-wrap justify-center gap-2">

        <Badge variant="brand">
          Hybrid retrieval
        </Badge>

        <Badge variant="default">
          Dependency context
        </Badge>

        <Badge variant="default">
          AI investigation
        </Badge>

      </div>


      <Button
        size="sm"
        variant="outline"
        className="mt-6"
        onClick={onCancel}
      >

        Cancel request

      </Button>


      <p className="mt-3 text-[10px] text-muted-text">
        Cancelling stops the frontend request.
        Backend processing may continue.
      </p>

    </Card>

  )

}


// ----------------------------------------
// Main Bug Investigator workspace
// ----------------------------------------

function BugInvestigatorContent() {

  const navigate = useNavigate()


  const {

    repository,

    repositoryId,

    isRepositoryReady,

    investigation,

    result,

    error,

    durationMs,

    isInvestigating,

    isCompleted,

    isFailed,

    isCancelled,

    runInvestigation,

    cancelInvestigation,

    retryInvestigation,

    resetInvestigation,

  } = useBugInvestigation()


  const [errorText, setErrorText] =
    useState('')


  // ----------------------------------------
  // Input handlers
  // ----------------------------------------

  const handleErrorChange = value => {

    if (isInvestigating) return

    setErrorText(value)

    resetInvestigation()

  }


  const handleReset = () => {

    if (isInvestigating) return

    setErrorText('')

    resetInvestigation()

  }


  const handleRunInvestigation = () => {

    if (

      !repositoryId ||

      !isRepositoryReady ||

      isInvestigating ||

      !errorText.trim()

    ) {

      return

    }

    void runInvestigation(errorText)

  }


  const handleRetry = () => {

    if (

      !isRepositoryReady ||

      isInvestigating

    ) {

      return

    }

    void retryInvestigation()

  }


  // ----------------------------------------
  // No repository selected
  // ----------------------------------------

  if (!repository) {

    return (

      <div className="flex min-h-[60vh] items-center justify-center p-6">

        <EmptyState

          icon={FolderGit2}

          title="No repository selected"

          description="Select and index a repository before investigating errors or stack traces."

          actionLabel="Manage repositories"

          onAction={() =>
            navigate('/repositories')
          }

        />

      </div>

    )

  }


  // ----------------------------------------
  // Workspace interface
  // ----------------------------------------

  return (

    <div className="ambient-background min-h-full">

      <div className="mx-auto max-w-[1600px] space-y-5 p-4 sm:p-6 lg:p-8">

        {/* Page header */}

        <header className="flex flex-wrap items-start justify-between gap-4">

          <div className="min-w-0">

            <div className="mb-3 flex items-center gap-2">

              <Bug
                size={18}
                className="text-lavender"
              />

              <span className="text-[10px] font-semibold uppercase tracking-wider text-lavender">

                AI Intelligence

              </span>

            </div>


            <h1 className="text-2xl font-semibold tracking-tight sm:text-3xl">

              Bug Root-Cause Investigator

            </h1>


            <p className="mt-2 max-w-2xl text-sm leading-relaxed text-secondary-text">

              Investigate errors using repository code,
              dependency relationships and AI-powered
              debugging recommendations.

            </p>


            <div className="mt-3 flex flex-wrap items-center gap-2">

              <Badge variant="brand">

                {repository.repository_name}

              </Badge>


              <Badge
                variant={
                  isRepositoryReady
                    ? 'success'
                    : 'warning'
                }
              >

                {isRepositoryReady
                  ? 'Repository ready'
                  : 'Indexing required'}

              </Badge>


              <Badge variant="default">

                Hybrid RAG

              </Badge>

            </div>

          </div>


          <Button

            variant="outline"

            icon={Network}

            disabled={isInvestigating}

            onClick={() =>
              navigate('/dependencies')
            }

          >

            Dependency graph

          </Button>

        </header>


        {/* Repository readiness warning */}

        {!isRepositoryReady && (

          <Alert
            variant="warning"
            title="Repository is not ready"
          >

            <p>

              Complete repository parsing and indexing
              before starting a bug investigation.

            </p>


            <Button

              size="sm"

              variant="outline"

              icon={ArrowRight}

              className="mt-3"

              onClick={() =>
                navigate('/repositories')
              }

            >

              Manage repository

            </Button>

          </Alert>

        )}


        {/* Main investigation interface */}

        <div className="grid min-w-0 items-start gap-5 xl:grid-cols-[minmax(0,1fr)_320px]">

          <BugForm

            errorText={errorText}

            onErrorChange={handleErrorChange}

            onSubmit={handleRunInvestigation}

            onCancel={cancelInvestigation}

            onReset={handleReset}

            isInvestigating={isInvestigating}

            disabled={!isRepositoryReady}

          />


          <InvestigationInformation />

        </div>


        {/* Investigation loading */}

        {isInvestigating && (

          <InvestigationLoading
            onCancel={cancelInvestigation}
          />

        )}


        {/* Investigation failed */}

        {isFailed && (

          <Alert

            variant="danger"

            title="Bug investigation failed"

          >

            <div className="flex items-start gap-2">

              <AlertTriangle
                size={17}
                className="shrink-0"
              />

              <p>

                {error ||
                  'Unable to complete the investigation.'}

              </p>

            </div>


            <Button

              size="sm"

              variant="outline"

              icon={RotateCcw}

              className="mt-3"

              disabled={!isRepositoryReady}

              onClick={handleRetry}

            >

              Retry investigation

            </Button>

          </Alert>

        )}


        {/* Investigation cancelled */}

        {isCancelled && (

          <Alert

            variant="warning"

            title="Investigation cancelled"

          >

            <p>

              The frontend investigation request was
              cancelled. Your submitted error is still
              available in the input form.

            </p>


            <Button

              size="sm"

              variant="outline"

              icon={RotateCcw}

              className="mt-3"

              disabled={
                !isRepositoryReady ||
                !investigation.errorText
              }

              onClick={handleRetry}

            >

              Restart investigation

            </Button>

          </Alert>

        )}


        {/* Completed investigation */}

        {isCompleted && result && (

  <BugResults
    result={result}
    errorText={investigation.errorText}
    durationMs={durationMs}
  />

)}


        {/* Workspace limitations */}

        <p className="text-center text-[10px] leading-relaxed text-muted-text">

          CodebaseMind uses indexed repository evidence
          and AI-generated hypotheses. It does not execute
          code, reproduce runtime failures or automatically
          apply fixes.

        </p>

      </div>

    </div>

  )

}


// ----------------------------------------
// Repository-aware page wrapper
// ----------------------------------------

export default function BugInvestigatorPage() {

  const {

    activeRepositoryId,

    initialized,

    loading,

  } = useRepository()


  if (loading && !initialized) {

    return (

      <div className="space-y-5 p-6">

        <Skeleton className="h-12 w-72" />

        <Skeleton className="h-24 rounded-xl" />

        <div className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_320px]">

          <Skeleton className="h-[480px] rounded-2xl" />

          <Skeleton className="h-[400px] rounded-2xl" />

        </div>

      </div>

    )

  }


  return (

    <BugInvestigatorContent

      key={
        activeRepositoryId || 'no-repository'
      }

    />

  )

}