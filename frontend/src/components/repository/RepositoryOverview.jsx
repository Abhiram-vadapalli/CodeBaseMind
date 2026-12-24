
import {
  Files,
  Layers,
  Database,
  HardDrive,
  GitFork,
  FileArchive,
  GitBranch,
  CircleCheck,
  AlertCircle,
  Copy,
  ExternalLink,
} from 'lucide-react'

import { motion } from 'framer-motion'

import { toast } from 'sonner'

import Card from '../ui/Card'

import { Badge } from '../ui'
function StatCard({
  label,
  value,
  description,
  icon: Icon,
}) {
  return (
    <Card className="min-w-0">

      <div className="flex items-center justify-between gap-3">

        <span className="text-xs text-secondary-text">
          {label}
        </span>

        <div className="rounded-lg bg-brand/10 p-2 text-lavender">
          <Icon size={18} />
        </div>

      </div>

      <p className="mt-4 break-words text-2xl font-semibold tracking-tight">
        {value}
      </p>

      <p className="mt-2 text-[11px] leading-relaxed text-muted-text">
        {description}
      </p>

    </Card>
  )
}


function MetadataRow({ label, children }) {
  return (
    <div className="flex flex-wrap items-start justify-between gap-2 border-b border-divider py-3 last:border-0">

      <span className="text-xs text-secondary-text">
        {label}
      </span>

      <div className="min-w-0 break-all text-right text-xs font-medium">
        {children}
      </div>

    </div>
  )
}


export default function RepositoryOverview({
  repository,
  analytics,
  filesAvailable = false,
}) {

  if (!repository) return null


  const isGithub = repository.source === 'github'

  const SourceIcon = isGithub
    ? GitFork
    : FileArchive


  const coverage = Math.max(
    0,
    Math.min(100, analytics.indexingCoverage)
  )


  const handleCopyId = async () => {
    try {

      await navigator.clipboard.writeText(
        repository.repository_id
      )

      toast.success('Repository ID copied.')

    } catch {

      toast.error('Unable to copy repository ID.')

    }
  }


  const getGithubUrl = () => {
    try {

      const url = new URL(repository.github_url)

      if (
        url.protocol === 'https:' &&
        url.hostname === 'github.com' &&
        !url.username &&
        !url.password
      ) {
        return url.href
      }

    } catch {
      return null
    }

    return null
  }


  const githubUrl = isGithub
    ? getGithubUrl()
    : null


  return (
    <div className="space-y-5">

      {/* Repository statistics */}

      <div className="grid gap-4 sm:grid-cols-2 2xl:grid-cols-4">

        <StatCard
          label="Repository files"
          value={analytics.totalFiles}
          description={
            filesAvailable
              ? `${analytics.listedFiles} files available in explorer`
              : 'Total imported files'
          }
          icon={Files}
        />

        <StatCard
          label="Code chunks"
          value={analytics.totalChunks}
          description="Extracted repository chunks"
          icon={Layers}
        />

        <StatCard
          label="Indexed chunks"
          value={analytics.indexedChunks}
          description="Chunks stored in vector database"
          icon={Database}
        />

        <StatCard
          label="Listed file size"
          value={
            filesAvailable
              ? analytics.formattedSize
              : '—'
          }
          description="Combined size of listed files"
          icon={HardDrive}
        />

      </div>


      <div className="grid gap-4 2xl:grid-cols-2">

        {/* Repository information */}

        <Card>

          <div className="mb-4 flex items-start gap-3">

            <div className="rounded-xl bg-brand/10 p-3 text-lavender">
              <SourceIcon size={23} />
            </div>

            <div className="min-w-0">

              <h2 className="break-all text-base font-semibold">
                {repository.repository_name}
              </h2>

              <p className="mt-1 text-xs text-muted-text">
                Repository information
              </p>

            </div>

          </div>


          <MetadataRow label="Source">
            {isGithub ? 'GitHub' : 'ZIP archive'}
          </MetadataRow>


          <MetadataRow label="Processing status">

            <Badge
              variant={
                repository.ready_for_rag
                  ? 'success'
                  : repository.status === 'error'
                    ? 'danger'
                    : 'warning'
              }
            >
              {repository.ready_for_rag
                ? 'Ready for RAG'
                : repository.status || 'Not processed'}
            </Badge>

          </MetadataRow>


          {repository.branch && (
            <MetadataRow label="Branch">

              <span className="flex items-center gap-1.5">
                <GitBranch size={13} />
                {repository.branch}
              </span>

            </MetadataRow>
          )}


          {repository.github_owner && (
            <MetadataRow label="Owner">
              {repository.github_owner}
            </MetadataRow>
          )}


          {repository.original_filename && (
            <MetadataRow label="Original filename">
              {repository.original_filename}
            </MetadataRow>
          )}


          <MetadataRow label="Most common file type">

            {filesAvailable
              ? analytics.dominantLanguage
              : 'Unavailable'}

          </MetadataRow>


          <div className="mt-4 rounded-xl border border-divider bg-void p-3">

            <div className="flex items-center justify-between gap-2">

              <span className="text-[10px] uppercase tracking-wider text-muted-text">
                Repository ID
              </span>

              <button
                type="button"
                onClick={handleCopyId}
                aria-label="Copy repository ID"
                className="text-muted-text hover:text-lavender"
              >
                <Copy size={14} />
              </button>

            </div>

            <p className="mt-2 break-all font-mono text-[11px] text-secondary-text">
              {repository.repository_id}
            </p>

          </div>


          {githubUrl && (

            <a
              href={githubUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="mt-4 inline-flex items-center gap-2 text-xs text-lavender hover:underline"
            >

              View on GitHub

              <ExternalLink size={13} />

            </a>

          )}

        </Card>


        {/* Indexing coverage */}

        <Card>

          <div className="flex items-center justify-between gap-3">

            <div>

              <h2 className="text-base font-semibold">
                Indexing coverage
              </h2>

              <p className="mt-1 text-xs text-muted-text">
                Vector database synchronization
              </p>

            </div>

            <div className="rounded-xl bg-brand/10 p-3 text-lavender">
              <Database size={22} />
            </div>

          </div>


          <div className="my-6">

            <div className="mb-3 flex items-end justify-between">

              <span className="text-4xl font-semibold tracking-tight text-lavender">
                {coverage}%
              </span>

              <span className="text-xs text-secondary-text">
                {analytics.matchedChunks} / {analytics.totalChunks} matched
              </span>

            </div>


            <div
              className="h-3 overflow-hidden rounded-full bg-elevated"
              role="progressbar"
              aria-label="Indexing coverage"
              aria-valuenow={coverage}
              aria-valuemin={0}
              aria-valuemax={100}
            >

              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${coverage}%` }}
                transition={{ duration: 0.6 }}
                className="h-full rounded-full bg-linear-to-r from-brand to-lavender"
              />

            </div>

          </div>


          <MetadataRow label="Extracted chunks">
            {analytics.totalChunks}
          </MetadataRow>

          <MetadataRow label="Indexed chunks">
            {analytics.indexedChunks}
          </MetadataRow>

          <MetadataRow label="Verified matching chunks">
            {analytics.matchedChunks}
          </MetadataRow>


          <MetadataRow label="Vector collection">

            {repository.collection_exists
              ? 'Available'
              : 'Not available'}

          </MetadataRow>


          <div className={`mt-5 flex items-start gap-3 rounded-xl border p-4 ${
            repository.ready_for_rag
              ? 'border-success/20 bg-success/5'
              : 'border-warning/20 bg-warning/5'
          }`}>

            {repository.ready_for_rag ? (

              <CircleCheck
                size={19}
                className="shrink-0 text-success"
              />

            ) : (

              <AlertCircle
                size={19}
                className="shrink-0 text-warning"
              />

            )}


            <div>

              <p className="text-xs font-medium">

                {repository.ready_for_rag
                  ? 'Repository is ready for AI retrieval'
                  : 'Repository requires processing'}

              </p>

              <p className="mt-1 text-[11px] leading-relaxed text-secondary-text">

                {repository.ready_for_rag
                  ? 'Stored chunks and vector index metadata are synchronized.'
                  : 'Complete parsing and indexing to enable repository-aware AI responses.'}

              </p>

            </div>

          </div>

        </Card>

      </div>

    </div>
  )
}
