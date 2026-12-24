import { useState } from 'react'

import {
  SearchCode,
  FileCode2,
  Copy,
  ChevronDown,
  ChevronUp,
} from 'lucide-react'

import { toast } from 'sonner'

import {
  Card,
  Badge,
  Button,
} from '../ui'


export default function BugSourceEvidence({
  analytics,
}) {

  const [expanded, setExpanded] = useState(true)

  const [showAll, setShowAll] = useState(false)

  const sources = analytics.sources

  const visibleSources = showAll
    ? sources
    : sources.slice(0, 8)


  const handleCopy = async source => {

    const reference = [

      source.file_path || 'Unknown file',

      source.start_line != null
        ? `Lines ${source.start_line}-${source.end_line ?? source.start_line}`
        : '',

      source.chunk_id || '',

    ].filter(Boolean).join('\n')

    try {

      await navigator.clipboard.writeText(reference)

      toast.success('Source reference copied.')

    } catch {

      toast.error('Unable to copy reference.')

    }

  }


  return (

    <Card className="min-w-0">

      <div className="flex flex-wrap items-center justify-between gap-3">

        <div className="flex items-center gap-2">

          <SearchCode
            size={19}
            className="text-lavender"
          />

          <h2 className="text-sm font-semibold">
            Retrieved source evidence
          </h2>

          <Badge variant="brand">
            {sources.length}
          </Badge>

        </div>

        <Button
          size="icon"
          variant="ghost"
          aria-label="Toggle source evidence"
          aria-expanded={expanded}
          onClick={() =>
            setExpanded(previous => !previous)
          }
        >

          {expanded
            ? <ChevronUp size={17} />
            : <ChevronDown size={17} />}

        </Button>

      </div>


      {expanded && (

        <>

          <div className="mt-4 grid grid-cols-3 gap-2">

            {[
              {
                label: 'Semantic',
                value: analytics.semanticMatches,
              },
              {
                label: 'Keyword',
                value: analytics.keywordMatches,
              },
              {
                label: 'Both methods',
                value: analytics.hybridMatches,
              },
            ].map(item => (

              <div
                key={item.label}
                className="rounded-lg border border-divider bg-void p-3 text-center"
              >

                <p className="text-lg font-semibold">
                  {item.value}
                </p>

                <p className="mt-1 text-[10px] text-secondary-text">
                  {item.label}
                </p>

              </div>

            ))}

          </div>


          <div className="mt-4 space-y-3">

            {visibleSources.map((source, index) => (

              <div
                key={`${source.chunk_id || 'source'}-${index}`}
                className="rounded-xl border border-divider bg-void p-3"
              >

                <div className="flex items-start gap-2">

                  <FileCode2
                    size={16}
                    className="shrink-0 text-lavender"
                  />

                  <div className="min-w-0 flex-1">

                    <p className="break-all font-mono text-[11px] font-medium">
                      {source.file_path || 'Unknown file'}
                    </p>

                    {source.start_line != null && (

                      <p className="mt-1 text-[10px] text-muted-text">
                        Lines {source.start_line}
                        {' – '}
                        {source.end_line ?? source.start_line}
                      </p>

                    )}

                  </div>

                  <Button
                    size="icon"
                    variant="ghost"
                    aria-label="Copy source reference"
                    onClick={() =>
                      handleCopy(source)
                    }
                  >
                    <Copy size={14} />
                  </Button>

                </div>


                <div className="mt-3 flex flex-wrap gap-2">

                  {(source.matched_by || []).map((method, i) => (

                    <Badge
                      key={`${method}-${i}`}
                      variant={
                        method === 'semantic'
                          ? 'brand'
                          : 'info'
                      }
                    >
                      {String(method)}
                    </Badge>

                  ))}

                  {typeof source.rrf_score === 'number' &&
                    Number.isFinite(source.rrf_score) && (

                      <Badge variant="default">
                        RRF {source.rrf_score.toFixed(4)}
                      </Badge>

                    )}

                </div>


                {source.chunk_id && (

                  <p className="mt-2 break-all font-mono text-[9px] text-muted-text">
                    {source.chunk_id}
                  </p>

                )}

              </div>

            ))}


            {sources.length === 0 && (

              <p className="py-8 text-center text-xs text-muted-text">
                No source references were returned.
              </p>

            )}

          </div>


          {sources.length > 8 && (

            <Button
              size="sm"
              variant="outline"
              className="mt-4"
              onClick={() =>
                setShowAll(previous => !previous)
              }
            >

              {showAll
                ? 'Show fewer sources'
                : `Show all ${sources.length} sources`}

            </Button>

          )}


          <p className="mt-4 text-[10px] leading-relaxed text-muted-text">
            RRF scores represent retrieval ranking,
            not root-cause confidence. Semantic and
            keyword counts may overlap. Source references
            identify indexed evidence, not executed code.
          </p>

        </>

      )}

    </Card>

  )

}