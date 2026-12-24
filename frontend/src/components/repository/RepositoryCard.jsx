
import {
  GitFork,
  FileArchive,
  FileCode2,
  Database,
  Layers,
  ArrowRight,
  Play,
  CircleCheck,
} from 'lucide-react'

import {
  Card,
  Badge,
  Button,
} from '../ui'


const STATUS_CONFIG = {
  uploaded: {
    label: 'Uploaded',
    variant: 'brand',
  },
  parsed: {
    label: 'Parsed',
    variant: 'info',
  },
  indexed: {
    label: 'Indexed',
    variant: 'success',
  },
  partially_indexed: {
    label: 'Partially indexed',
    variant: 'warning',
  },
  no_chunks: {
    label: 'No usable chunks',
    variant: 'warning',
  },
  error: {
    label: 'Error',
    variant: 'danger',
  },
}


export default function RepositoryCard({
  repository,
  active = false,
  disabled = false,
  onSelect,
  onProcess,
  onOpen,
}) {

  const ready =
    repository.ready_for_rag === true

  const isGithub =
    repository.source === 'github'

  const SourceIcon =
    isGithub ? GitFork : FileArchive

  const status = ready
    ? {
        label: 'Ready for RAG',
        variant: 'success',
      }
    : STATUS_CONFIG[repository.status] || {
        label: repository.status || 'Unknown',
        variant: 'default',
      }


  const metrics = [
    {
      label: 'Files',
      value:
        repository.total_files ??
        repository.file_count ??
        '—',
      icon: FileCode2,
    },
    {
      label: 'Chunks',
      value: repository.total_chunks ?? '—',
      icon: Layers,
    },
    {
      label: 'Indexed',
      value: repository.indexed_chunks ?? '—',
      icon: Database,
    },
  ]


  return (

    <Card
      hover={!disabled}
      className={`flex h-full min-w-0 flex-col ${
        active
          ? 'border-brand/60 shadow-glow'
          : ''
      }`}
    >

      {/* Repository identity */}

      <div className="flex items-start gap-3">

        <div className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-brand/15 text-lavender">
          <SourceIcon size={23} />
        </div>

        <div className="min-w-0 flex-1">

          <h3
            title={repository.repository_name}
            className="break-words text-sm font-semibold"
          >
            {repository.repository_name ||
              repository.repository_id}
          </h3>

          <p className="mt-1 break-words text-xs text-muted-text">

            {isGithub
              ? `GitHub${repository.branch
                  ? ` · ${repository.branch}`
                  : ''}`
              : 'ZIP archive'}

          </p>

        </div>

      </div>


      {/* Status */}

      <div className="mt-4 flex flex-wrap items-center gap-2">

        <Badge variant={status.variant} dot>
          {status.label}
        </Badge>

        {active && (
          <Badge variant="brand">
            Active
          </Badge>
        )}

      </div>


      {/* Repository metrics */}

      <div className="my-5 grid grid-cols-3 gap-2">

        {metrics.map((metric) => {

          const Icon = metric.icon

          return (

            <div
              key={metric.label}
              className="min-w-0 rounded-xl border border-divider bg-void p-3"
            >

              <Icon
                size={16}
                className="mb-2 text-muted-text"
              />

              <p className="text-lg font-semibold">
                {metric.value}
              </p>

              <p className="text-[10px] text-muted-text">
                {metric.label}
              </p>

            </div>

          )

        })}

      </div>


      {/* Backend warnings */}

      {repository.warnings?.length > 0 && (

        <p className="mb-4 text-xs leading-relaxed text-muted-text">
          {repository.warnings[0]}
        </p>

      )}


      {/* Actions */}

      <div className="mt-auto space-y-2 border-t border-divider pt-4">

        <Button
          className="w-full"
          icon={ready ? ArrowRight : Play}
          disabled={disabled}
          onClick={() =>
            ready
              ? onOpen(repository)
              : onProcess(repository)
          }
        >

          {ready
            ? 'Open AI workspace'
            : 'Process repository'}

        </Button>


        <Button
          variant="ghost"
          className="w-full"
          icon={active ? CircleCheck : undefined}
          disabled={disabled || active}
          onClick={() => onSelect(repository)}
        >

          {active
            ? 'Active repository'
            : 'Set as active'}

        </Button>

      </div>

    </Card>

  )

}
