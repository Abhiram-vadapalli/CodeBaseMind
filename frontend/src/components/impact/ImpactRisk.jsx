
import {
  ShieldAlert,
  Info,
  AlertTriangle,
  Network,
} from 'lucide-react'

import {
  Card,
  Badge,
} from '../ui'


export default function ImpactRisk({

  analytics,

  proposedChange = '',

}) {

  const indicators = [

    {
      label: 'Directly dependent nodes',
      value: analytics.totalDirect,
    },

    {
      label: 'Indirectly dependent nodes',
      value: analytics.totalIndirect,
    },

    {
      label: 'Distinct affected file paths',
      value: analytics.totalUniqueFilePaths,
    },

    {
      label: 'Maximum propagation depth',
      value: analytics.graphConsistent
        ? analytics.maxDepth
        : 'Unavailable',
    },

  ]


  const coverage = analytics.impactCoverage


  return (

    <Card>

      <div className="flex items-start gap-3">

        <div className="rounded-xl border border-warning/20 bg-warning/10 p-3 text-warning">

          <ShieldAlert size={23} />

        </div>


        <div>

          <h2 className="text-sm font-semibold">

            Structural risk indicators

          </h2>


          <p className="mt-1 text-xs text-secondary-text">

            Measurable dependency exposure, not a probability of failure.

          </p>

        </div>

      </div>


      <div className="mt-5 rounded-xl border border-divider bg-void p-4">

        <div className="flex items-center justify-between gap-3">

          <span className="text-xs text-secondary-text">

            Dependency exposure

          </span>


          <Network
            size={17}
            className="text-lavender"
          />

        </div>


        <p className="mt-3 text-3xl font-semibold tabular-nums">

          {coverage === null
            ? 'N/A'
            : `${coverage}%`}

        </p>


        {coverage !== null && (

          <div className="mt-4 h-2 overflow-hidden rounded-full bg-elevated">

            <div
              className="h-full rounded-full bg-brand"
              style={{
                width: `${Math.min(100, coverage)}%`,
              }}
            />

          </div>

        )}


        <p className="mt-3 text-[10px] leading-relaxed text-muted-text">

          Percentage of other graph nodes identified
          as potentially affected.

        </p>

      </div>


      <div className="mt-5 space-y-3">

        {indicators.map(item => (

          <div
            key={item.label}
            className="flex items-center justify-between gap-3 border-b border-divider pb-3"
          >

            <span className="text-xs text-secondary-text">

              {item.label}

            </span>


            <span className="text-xs font-semibold tabular-nums">

              {item.value}

            </span>

          </div>

        ))}

      </div>


      <div className="mt-5 space-y-3">

        <div className="flex items-center justify-between gap-3">

          <span className="text-xs text-secondary-text">

            Change description

          </span>


          <Badge variant={
            proposedChange.trim()
              ? 'info'
              : 'warning'
          }>

            {proposedChange.trim()
              ? 'Provided'
              : 'Not specified'}

          </Badge>

        </div>


        {analytics.totalAffected === 0 && (

          <div className="flex items-start gap-2 rounded-xl border border-warning/20 bg-warning/5 p-3">

            <AlertTriangle
              size={17}
              className="shrink-0 text-warning"
            />


            <p className="text-[11px] leading-relaxed text-secondary-text">

              Zero detected dependencies does not
              guarantee that a proposed change is safe.

            </p>

          </div>

        )}


        <div className="flex items-start gap-2 rounded-xl border border-brand/20 bg-brand/5 p-3">

          <Info
            size={17}
            className="shrink-0 text-lavender"
          />


          <p className="text-[11px] leading-relaxed text-secondary-text">

            Runtime behavior, dynamic imports,
            external integrations and unresolved
            dependencies may not be captured by
            static analysis.

          </p>

        </div>

      </div>

    </Card>

  )

}
