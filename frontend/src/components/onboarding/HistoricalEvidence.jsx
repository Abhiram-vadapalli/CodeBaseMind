import {
  History,
  GitCommitHorizontal,
  FileText,
  Database,
} from 'lucide-react'

import {
  Card,
  Badge,
  Alert,
  EmptyState,
} from '../ui'


function EvidenceItem({ label, value }) {

  if (value == null || value === '') return null

  return (

    <div className="space-y-1">

      <p className="text-xs text-muted-text">
        {label}
      </p>

      <p className="break-all text-sm text-secondary-text">
        {typeof value === 'object'
          ? JSON.stringify(value)
          : String(value)}
      </p>

    </div>

  )

}


export default function HistoricalEvidence({ report }) {

  if (!report) return null

  const sources = report.sources

  const hasSources = Array.isArray(sources)
    ? sources.length > 0
    : Boolean(
        sources &&
        typeof sources === 'object' &&
        Object.keys(sources).length
      )


  return (

    <Card className="space-y-5">

      <div className="flex items-center gap-3">

        <History size={23} className="text-lavender" />

        <div>

          <h2 className="font-semibold text-primary-text">
            Repository Evidence
          </h2>

          <p className="text-sm text-muted-text">
            Source references and historical context supplied to the AI.
          </p>

        </div>

      </div>


      <div className="grid gap-3 sm:grid-cols-2">

        <div className="rounded-xl border border-divider p-4">

          <GitCommitHorizontal
            size={20}
            className="mb-3 text-lavender"
          />

          <p className="mb-2 text-sm text-secondary-text">
            Git memory
          </p>

          <Badge
            variant={
              report.git_memory_available === true
                ? 'success'
                : 'default'
            }
          >
            {report.git_memory_available === true
              ? 'Available'
              : report.git_memory_available === false
                ? 'Unavailable'
                : 'Unknown'}
          </Badge>

        </div>


        <div className="rounded-xl border border-divider p-4">

          <Database
            size={20}
            className="mb-3 text-lavender"
          />

          <p className="mb-2 text-sm text-secondary-text">
            Development decisions
          </p>

          <Badge
            variant={
              report.decision_memory_available === true
                ? 'success'
                : 'default'
            }
          >
            {report.decision_memory_available === true
              ? 'Available'
              : report.decision_memory_available === false
                ? 'Unavailable'
                : 'Unknown'}
          </Badge>

        </div>

      </div>


      {report.snapshot_verified === false && (

        <Alert
          variant="warning"
          title="Repository snapshot not verified"
        >

          Historical evidence may represent a different repository
          state from the currently analyzed source files.

        </Alert>

      )}


      {hasSources ? (

        <div className="space-y-3">

          {Array.isArray(sources) ? (

            sources.map((source, index) => (

              <details
                key={index}
                className="rounded-xl border border-divider p-4"
              >

                <summary className="cursor-pointer text-sm text-primary-text">

                  <FileText
                    size={15}
                    className="mr-2 inline text-lavender"
                  />

                  {source?.title ||
                    source?.file_path ||
                    source?.short_hash ||
                    source?.commit_hash ||
                    `Evidence ${index + 1}`}

                </summary>

                <div className="mt-4 space-y-3">

                  {source && typeof source === 'object' ? (

                    Object.entries(source).map(([key, value]) => (

                      <EvidenceItem
                        key={key}
                        label={key.replaceAll('_', ' ')}
                        value={value}
                      />

                    ))

                  ) : (

                    <EvidenceItem
                      label="Source"
                      value={source}
                    />

                  )}

                </div>

              </details>

            ))

          ) : (

            Object.entries(sources).map(([category, entries]) => (

              <details
                key={category}
                className="rounded-xl border border-divider p-4"
              >

                <summary className="cursor-pointer text-sm capitalize text-primary-text">

                  {category.replaceAll('_', ' ')}

                  {Array.isArray(entries)
                    ? ` (${entries.length})`
                    : ''}

                </summary>

                <div className="mt-4 space-y-3">

                  {(Array.isArray(entries)
                    ? entries
                    : [entries]
                  ).map((entry, index) => (

                    <div
                      key={index}
                      className="space-y-2 rounded-lg bg-workspace p-3"
                    >

                      {entry && typeof entry === 'object' ? (

                        Object.entries(entry).map(([key, value]) => (

                          <EvidenceItem
                            key={key}
                            label={key.replaceAll('_', ' ')}
                            value={value}
                          />

                        ))

                      ) : (

                        <EvidenceItem
                          label="Reference"
                          value={entry}
                        />

                      )}

                    </div>

                  ))}

                </div>

              </details>

            ))

          )}

        </div>

      ) : (

        <EmptyState
          icon={History}
          title="No source references returned"
          description="The report does not contain a separate source evidence collection."
        />

      )}


      <p className="text-xs text-muted-text">

        Historical references provide context but do not independently
        prove developer intentions or architectural decisions.

      </p>

    </Card>

  )

}