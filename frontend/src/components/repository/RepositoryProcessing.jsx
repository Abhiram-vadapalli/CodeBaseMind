
import {
  BrainCircuit,
  CircleCheck,
  CircleAlert,
  LoaderCircle,
  Circle,
  RefreshCw,
  ArrowRight,
  Database,
  FileCode2,
} from 'lucide-react'

import { motion } from 'framer-motion'

import {
  PIPELINE_STAGES,
} from '../../utils/repositoryPipeline'

import {
  Card,
  Badge,
  Button,
  Alert,
} from '../ui'


export default function RepositoryProcessing({
  processing,
  onContinue,
}) {

  const {
    pipeline,
    repository,
    repositoryId,
    error,
    isProcessing,
    isCompleted,
    isFailed,
    retryProcessing,
  } = processing


  if (pipeline.status === 'idle') {
    return null
  }


  const completedCount =
    pipeline.completedStages.length

  const totalStages =
    PIPELINE_STAGES.length

  const progress =
    (completedCount / totalStages) * 100


  return (

    <Card className="overflow-hidden">

      {/* Header */}

      <div className="mb-6 flex items-start gap-4">

        <div className="flex size-12 shrink-0 items-center justify-center rounded-2xl border border-brand/30 bg-brand/15 text-lavender">

          <BrainCircuit size={25} />

        </div>

        <div className="min-w-0 flex-1">

          <h2 className="text-lg font-semibold">

            {isCompleted
              ? 'Repository is ready'
              : 'Preparing your repository'}

          </h2>

          <p className="mt-1 break-all text-sm text-secondary-text">

            {repository?.repository_name ||
              repositoryId}

          </p>

        </div>

        <Badge

          variant={
            isCompleted
              ? 'success'
              : isFailed
                ? 'danger'
                : 'brand'
          }

          dot

        >

          {isCompleted
            ? 'Ready'
            : isFailed
              ? 'Failed'
              : 'Processing'}

        </Badge>

      </div>


      {/* Stage progress */}

      <div className="mb-6 space-y-3">

        <div className="flex items-center justify-between text-xs">

          <span className="text-secondary-text">

            Processing stages

          </span>

          <span className="font-medium text-lavender">

            {completedCount} of {totalStages} completed

          </span>

        </div>


        <div

          role="progressbar"

          aria-label="Completed processing stages"

          aria-valuemin={0}

          aria-valuemax={totalStages}

          aria-valuenow={completedCount}

          className="h-2 overflow-hidden rounded-full bg-elevated"

        >

          <motion.div

            initial={{ width: 0 }}

            animate={{
              width: `${progress}%`,
            }}

            transition={{
              duration: 0.3,
            }}

            className={`h-full rounded-full ${
              isCompleted
                ? 'bg-success'
                : 'bg-brand'
            }`}

          />

        </div>

        <p className="text-xs text-muted-text">

          Progress represents completed stages, not elapsed time.

        </p>

      </div>


      {/* Pipeline stages */}

      <div className="space-y-3">

        {PIPELINE_STAGES.map((stage) => {

          const completed =
            pipeline.completedStages.includes(
              stage.id
            )

          const active =
            pipeline.stage === stage.id &&
            isProcessing

          const failed =
            pipeline.stage === stage.id &&
            isFailed


          const StageIcon =
            failed
              ? CircleAlert
              : completed
                ? CircleCheck
                : active
                  ? LoaderCircle
                  : Circle


          return (

            <div

              key={stage.id}

              className={`flex items-start gap-3 rounded-xl border p-4 ${
                failed
                  ? 'border-danger/30 bg-danger/5'
                  : active
                    ? 'border-brand/40 bg-brand/5'
                    : 'border-divider bg-void'
              }`}

            >

              <div className={`flex size-9 shrink-0 items-center justify-center rounded-lg ${
                failed
                  ? 'bg-danger/10 text-danger'
                  : completed
                    ? 'bg-success/10 text-success'
                    : active
                      ? 'bg-brand/15 text-lavender'
                      : 'bg-elevated text-muted-text'
              }`}>

                <StageIcon

                  size={19}

                  className={
                    active
                      ? 'animate-spin motion-reduce:animate-none'
                      : ''
                  }

                />

              </div>


              <div className="min-w-0 flex-1">

                <h3 className="text-sm font-medium">

                  {stage.label}

                </h3>

                <p className="mt-1 text-xs leading-relaxed text-muted-text">

                  {stage.description}

                </p>

              </div>


              <span className={`shrink-0 text-xs ${
                failed
                  ? 'text-danger'
                  : completed
                    ? 'text-success'
                    : active
                      ? 'text-lavender'
                      : 'text-muted-text'
              }`}>

                {failed
                  ? 'Failed'
                  : completed
                    ? 'Done'
                    : active
                      ? 'Running'
                      : 'Waiting'}

              </span>

            </div>

          )

        })}

      </div>


      {/* Actual repository metrics */}

      {repository && (

        <div className="mt-5 grid grid-cols-2 gap-3">

          <div className="rounded-xl border border-divider bg-void p-4">

            <FileCode2

              size={19}

              className="mb-3 text-lavender"

            />

            <p className="text-xs text-muted-text">

              Code chunks

            </p>

            <p className="mt-1 text-xl font-semibold">

              {repository.total_chunks ?? 'Unknown'}

            </p>

          </div>


          <div className="rounded-xl border border-divider bg-void p-4">

            <Database

              size={19}

              className="mb-3 text-lavender"

            />

            <p className="text-xs text-muted-text">

              Indexed chunks

            </p>

            <p className="mt-1 text-xl font-semibold">

              {repository.indexed_chunks ?? 'Unknown'}

            </p>

          </div>

        </div>

      )}


      {/* Running information */}

      {isProcessing && (

        <p

          role="status"

          className="mt-5 text-xs leading-relaxed text-muted-text"

        >

          Keep this page open while processing.
          Embedding generation may take longer during
          the first run.

        </p>

      )}


      {/* Failure and retry */}

      {isFailed && (

        <div className="mt-5 space-y-4">

          <Alert

            variant="danger"

            title="Repository processing failed"

          >

            {error || 'An unexpected error occurred.'}

          </Alert>


          <p className="text-xs leading-relaxed text-muted-text">

            Retry will check the repository's current
            backend status before repeating any work.

          </p>


          <Button

            variant="secondary"

            icon={RefreshCw}

            onClick={retryProcessing}

            className="w-full"

          >

            Retry processing

          </Button>

        </div>

      )}


      {/* Completion */}

      {isCompleted && (

        <div className="mt-5 space-y-4">

          <Alert

            variant="success"

            title="Repository ready for AI analysis"

          >

            Source-code chunks and vector indexing
            have been verified successfully.

          </Alert>


          {typeof onContinue === 'function' && (

            <Button

              icon={ArrowRight}

              onClick={onContinue}

              className="w-full"

            >

              Open AI workspace

            </Button>

          )}

        </div>

      )}

    </Card>

  )

}
