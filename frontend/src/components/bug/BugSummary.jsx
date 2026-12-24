import {
  Bug,
  FileCode2,
  SearchCode,
  Network,
  Clock,
  Terminal,
} from 'lucide-react'

import {
  Card,
  Badge,
} from '../ui'


function SummaryStat({
  icon: Icon,
  label,
  value,
  color,
}) {

  return (

    <Card className="min-w-0 p-4">

      <Icon
        size={19}
        style={{ color }}
      />

      <p className="mt-3 text-2xl font-semibold tabular-nums">
        {value ?? '—'}
      </p>

      <p className="mt-1 text-[11px] text-secondary-text">
        {label}
      </p>

    </Card>

  )

}


export default function BugSummary({
  analytics,
  durationMs,
}) {

  return (

    <section className="space-y-4">

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">

        <SummaryStat
          icon={SearchCode}
          label="Retrieved code chunks"
          value={analytics.totalChunks}
          color="#b6a1ff"
        />

        <SummaryStat
          icon={FileCode2}
          label="Relevant files"
          value={analytics.totalFiles}
          color="#60a5fa"
        />

        <SummaryStat
          icon={Network}
          label="Related dependencies"
          value={analytics.totalDependencies}
          color="#57d6ad"
        />

        <SummaryStat
          icon={Clock}
          label="Request duration"
          value={
            durationMs != null
              ? `${(durationMs / 1000).toFixed(1)}s`
              : null
          }
          color="#fbbf24"
        />

      </div>


      <Card className="min-w-0">

        <div className="flex flex-wrap items-center justify-between gap-3">

          <div className="flex items-center gap-2">

            <Bug
              size={19}
              className="text-lavender"
            />

            <h2 className="text-sm font-semibold">
              Parsed error information
            </h2>

          </div>

          <Badge variant="default">
            Backend extracted
          </Badge>

        </div>


        <div className="mt-4 grid gap-3 sm:grid-cols-2">

          {analytics.errorDetails.map(item => (

            <div
              key={item.label}
              className="min-w-0 rounded-xl border border-divider bg-void p-3"
            >

              <p className="text-[10px] text-muted-text">
                {item.label}
              </p>

              <pre className="mt-2 max-h-48 overflow-auto whitespace-pre-wrap break-all font-mono text-xs text-primary-text">
                {item.value}
              </pre>

            </div>

          ))}

        </div>


        {analytics.errorDetails.length === 0 && (

          <p className="mt-4 text-xs text-muted-text">
            No structured error details were returned.
          </p>

        )}


        {analytics.searchQuery && (

          <div className="mt-4 rounded-xl border border-brand/20 bg-brand/5 p-3">

            <div className="flex items-center gap-2">

              <Terminal
                size={15}
                className="text-lavender"
              />

              <p className="text-xs font-medium">
                Retrieval query
              </p>

            </div>

            <p className="mt-2 break-all font-mono text-[11px] text-secondary-text">
              {analytics.searchQuery}
            </p>

          </div>

        )}

      </Card>

    </section>

  )

}