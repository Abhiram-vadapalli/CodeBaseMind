
import {
  Network,
  GitBranch,
  FileCode2,
  Braces,
  Layers,
  ArrowDownRight,
} from 'lucide-react'

import {
  Card,
  Badge,
} from '../ui'


function SummaryStat({

  label,

  value,

  icon: Icon,

  color = 'text-lavender',

}) {

  return (

    <Card className="min-w-0 p-4">

      <div className="flex items-center justify-between gap-2">

        <span className="text-[11px] text-secondary-text">

          {label}

        </span>

        <Icon
          size={18}
          className={`shrink-0 ${color}`}
        />

      </div>


      <p className="mt-3 text-2xl font-semibold tabular-nums">

        {value}

      </p>

    </Card>

  )

}


export default function ImpactSummary({

  analytics,

  proposedChange = '',

}) {

  if (!analytics) return null


  const stats = [

    {
      label: 'Total affected nodes',
      value: analytics.totalAffected,
      icon: Network,
    },

    {
      label: 'Direct impact',
      value: analytics.totalDirect,
      icon: GitBranch,
      color: 'text-info',
    },

    {
      label: 'Indirect impact',
      value: analytics.totalIndirect,
      icon: ArrowDownRight,
      color: 'text-warning',
    },

    {
      label: 'Affected file nodes',
      value: analytics.totalAffectedFiles,
      icon: FileCode2,
    },

    {
      label: 'Affected function nodes',
      value: analytics.totalAffectedFunctions,
      icon: Braces,
    },

    {
      label: 'Maximum detected depth',
      value: analytics.graphConsistent
        ? analytics.maxDepth
        : 'N/A',
      icon: Layers,
    },

  ]


  const directPercentage = analytics.totalAffected

    ? analytics.totalDirect /
      analytics.totalAffected * 100

    : 0


  const indirectPercentage = analytics.totalAffected

    ? analytics.totalIndirect /
      analytics.totalAffected * 100

    : 0


  return (

    <section className="space-y-4">

      <Card>

        <div className="flex flex-wrap items-start justify-between gap-3">

          <div className="min-w-0">

            <p className="text-[10px] font-semibold uppercase tracking-wider text-lavender">

              Analyzed target

            </p>


            <h2 className="mt-2 break-all text-base font-semibold">

              {analytics.target.name}

            </h2>


            <p className="mt-2 break-all font-mono text-[11px] text-secondary-text">

              {analytics.target.id}

            </p>

          </div>


          <Badge variant="brand">

            {analytics.target.nodeType}

          </Badge>

        </div>


        <div className="mt-4 rounded-xl border border-divider bg-void p-4">

          <p className="text-[10px] font-medium uppercase text-muted-text">

            Proposed change

          </p>


          <p className="mt-2 whitespace-pre-wrap break-words text-xs leading-relaxed text-secondary-text">

            {proposedChange ||
              'No specific change provided.'}

          </p>

        </div>

      </Card>


      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">

        {stats.map(item => (

          <SummaryStat
            key={item.label}
            {...item}
          />

        ))}

      </div>


      <Card>

        <h3 className="text-sm font-semibold">

          Impact distribution

        </h3>


        {analytics.totalAffected > 0 ? (

          <>

            <div className="mt-5 flex h-3 overflow-hidden rounded-full bg-elevated">

              <div
                className="bg-info"
                style={{
                  width: `${directPercentage}%`,
                }}
              />


              <div
                className="bg-warning"
                style={{
                  width: `${indirectPercentage}%`,
                }}
              />

            </div>


            <div className="mt-4 flex flex-wrap justify-between gap-3">

              <div className="flex items-center gap-2">

                <span className="h-2.5 w-2.5 rounded-full bg-info" />

                <span className="text-xs text-secondary-text">

                  Direct: {analytics.totalDirect}

                  {' '}({directPercentage.toFixed(1)}%)

                </span>

              </div>


              <div className="flex items-center gap-2">

                <span className="h-2.5 w-2.5 rounded-full bg-warning" />

                <span className="text-xs text-secondary-text">

                  Indirect: {analytics.totalIndirect}

                  {' '}({indirectPercentage.toFixed(1)}%)

                </span>

              </div>

            </div>

          </>

        ) : (

          <p className="mt-4 text-xs text-secondary-text">

            No dependent nodes were detected.

          </p>

        )}

      </Card>

    </section>

  )

}
