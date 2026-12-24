
import { useState } from 'react'

import {
  FileCode2,
  GitCommitHorizontal,
  History,
  ChevronDown,
  ChevronRight,
  AlertTriangle,
  Copy,
} from 'lucide-react'

import { toast } from 'sonner'

import { Badge } from '../ui'


const retrievalLabels = {

  code_and_memory: 'Code + Memory',

  code_only: 'Source Code',

  memory_only: 'Repository Memory',

  no_evidence: 'No Evidence',

}


function CodeSourceCard({ source, index }) {

  const handleCopy = async () => {

    try {

      await navigator.clipboard.writeText(
        source.file_path || ''
      )

      toast.success('File path copied.')

    } catch {

      toast.error('Unable to copy file path.')

    }

  }


  const hasLines =

    source.start_line != null &&

    source.end_line != null


  return (

    <div className="rounded-xl border border-divider bg-panel p-3">

      <div className="flex items-start gap-3">

        <div className="shrink-0 rounded-lg bg-brand/10 p-2 text-lavender">

          <FileCode2 size={17} />

        </div>


        <div className="min-w-0 flex-1">

          <div className="mb-1 text-[10px] font-medium uppercase tracking-wider text-lavender">

            Source {index + 1}

          </div>


          <p className="break-all text-xs font-medium text-primary-text">

            {source.file_path || 'Unknown file'}

          </p>


          <p className="mt-1 text-[11px] text-muted-text">

            {hasLines
              ? `Lines ${source.start_line}–${source.end_line}`
              : 'Line information unavailable'
            }

          </p>

        </div>


        <button
          type="button"
          onClick={handleCopy}
          aria-label="Copy file path"
          title="Copy file path"
          className="shrink-0 text-muted-text hover:text-primary-text"
        >

          <Copy size={14} />

        </button>

      </div>


      <div className="mt-3 flex flex-wrap gap-1.5">

        {(source.matched_by || []).map(
          (method, methodIndex) => (

            <Badge
              key={`${method}-${methodIndex}`}
              variant="default"
            >

              {method === 'semantic'
                ? 'Semantic'
                : method === 'keyword'
                  ? 'BM25'
                  : method
              }

            </Badge>

          )
        )}


        {typeof source.rrf_score === 'number' && (

          <Badge variant="brand">

            RRF: {source.rrf_score.toFixed(4)}

          </Badge>

        )}

      </div>

    </div>

  )

}


function MemorySourceCard({ source }) {

  const [expanded, setExpanded] =
    useState(false)

  const commitHash =

    source.commit_hash ||

    source.short_hash


  const isCommit = Boolean(commitHash)

  const Icon = isCommit
    ? GitCommitHorizontal
    : History


  const title =

    source.title ||

    source.message ||

    source.summary ||

    (isCommit
      ? `Commit ${String(commitHash).slice(0, 8)}`
      : 'Repository memory reference'
    )


  return (

    <div className="rounded-xl border border-divider bg-panel p-3">

      <div className="flex items-start gap-3">

        <div className="rounded-lg bg-brand/10 p-2 text-lavender">

          <Icon size={16} />

        </div>


        <div className="min-w-0 flex-1">

          <p className="break-words text-xs font-medium leading-relaxed">

            {title}

          </p>


          {commitHash && (

            <p className="mt-1 break-all font-mono text-[10px] text-muted-text">

              {commitHash}

            </p>

          )}


          {source.decision_id != null && (

            <p className="mt-1 text-[10px] text-muted-text">

              Decision: {source.decision_id}

            </p>

          )}


          {source.status && (

            <div className="mt-2">

              <Badge variant="default">

                {source.status}

              </Badge>

            </div>

          )}

        </div>

      </div>


      <button
        type="button"
        onClick={() => setExpanded(!expanded)}
        className="mt-3 flex items-center gap-1 text-[11px] text-lavender"
      >

        {expanded
          ? <ChevronDown size={13} />
          : <ChevronRight size={13} />
        }

        {expanded
          ? 'Hide metadata'
          : 'View metadata'
        }

      </button>


      {expanded && (

        <pre className="mt-3 max-h-60 overflow-auto whitespace-pre-wrap break-all rounded-lg bg-void p-3 text-[10px] text-secondary-text">

          {JSON.stringify(source, null, 2)}

        </pre>

      )}

    </div>

  )

}


export default function SourceEvidence({

  message,

  compact = false,

  defaultExpanded = false,

}) {

  const [expanded, setExpanded] =
    useState(defaultExpanded)


  if (!message) {
    return null
  }


  const sources = Array.isArray(message.sources)

    ? message.sources

    : []


  const memorySources = Array.isArray(
    message.memorySources
  )

    ? message.memorySources

    : []


  const warnings = Array.isArray(message.warnings)

    ? message.warnings

    : []


  const totalEvidence =

    sources.length + memorySources.length


  return (

    <div className="mt-3 space-y-3">

      <div className="flex flex-wrap items-center gap-2">

        <Badge
          variant={
            message.retrievalMode === 'no_evidence'
              ? 'warning'
              : 'brand'
          }
        >

          {retrievalLabels[message.retrievalMode]
            || 'Repository Retrieval'}

        </Badge>


        <span className="text-[11px] text-muted-text">

          {totalEvidence} retrieved references

        </span>

      </div>


      {warnings.map((warning, index) => (

        <div
          key={index}
          className="flex items-start gap-2 rounded-lg border border-warning/20 bg-warning/5 p-3"
        >

          <AlertTriangle
            size={14}
            className="mt-0.5 shrink-0 text-warning"
          />

          <p className="text-[11px] leading-relaxed text-secondary-text">

            {warning}

          </p>

        </div>

      ))}


      {totalEvidence > 0 && (

        <>

          {!compact && (

            <button
              type="button"
              onClick={() => setExpanded(!expanded)}
              aria-expanded={expanded}
              className="flex w-full items-center justify-between rounded-lg border border-divider bg-panel px-3 py-2.5 text-xs text-secondary-text hover:border-brand/40"
            >

              <span className="flex items-center gap-2">

                <FileCode2 size={15} />

                Retrieved evidence ({totalEvidence})

              </span>


              {expanded
                ? <ChevronDown size={15} />
                : <ChevronRight size={15} />
              }

            </button>

          )}


          {(expanded || compact) && (

            <div className="space-y-3">

              {sources.length > 0 && (

                <section className="space-y-2">

                  <h4 className="text-[10px] font-semibold uppercase tracking-wider text-muted-text">

                    Source code

                  </h4>


                  {sources.map((source, index) => (

                    <CodeSourceCard
                      key={`${source.chunk_id || 'source'}-${index}`}
                      source={source}
                      index={index}
                    />

                  ))}

                </section>

              )}


              {memorySources.length > 0 && (

                <section className="space-y-2">

                  <h4 className="text-[10px] font-semibold uppercase tracking-wider text-muted-text">

                    Repository memory

                  </h4>


                  {memorySources.map(
                    (source, index) => (

                      <MemorySourceCard
                        key={index}
                        source={source}
                      />

                    )
                  )}

                </section>

              )}

            </div>

          )}

        </>

      )}


      {totalEvidence === 0 && (

        <p className="text-xs text-muted-text">

          No supporting references were returned.

        </p>

      )}

    </div>

  )

}
