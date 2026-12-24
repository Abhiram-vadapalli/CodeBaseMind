
import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  Tooltip,
} from 'recharts'

import { ChartPie } from 'lucide-react'

import { Card } from '../ui'


const COLORS = [
  '#9472f5',
  '#60a5fa',
  '#57d6ad',
  '#fbbf24',
  '#f472b6',
  '#fb923c',
  '#818cf8',
  '#22d3ee',
  '#a3e635',
  '#85859b',
]


function DistributionTooltip({ active, payload }) {

  if (!active || !payload?.length) {
    return null
  }

  const item = payload[0].payload


  return (
    <div className="rounded-xl border border-divider bg-elevated p-3 shadow-panel">

      <p className="text-xs font-semibold text-primary-text">
        {item.language}
      </p>

      <p className="mt-2 text-xs text-secondary-text">
        Files: {item.count}
      </p>

      <p className="mt-1 text-xs text-lavender">
        Distribution: {item.percentage}%
      </p>

    </div>
  )
}


export default function LanguageDistribution({
  distribution = [],
  loading = false,
  error = null,
}) {

  const totalFiles = distribution.reduce(
    (sum, item) => sum + item.count,
    0
  )


  return (
    <Card className="min-w-0">

      <div className="flex items-center justify-between gap-3">

        <div>

          <h2 className="text-base font-semibold">
            Language distribution
          </h2>

          <p className="mt-1 text-xs text-muted-text">
            Languages and file types by file count
          </p>

        </div>

        <div className="rounded-xl bg-brand/10 p-3 text-lavender">
          <ChartPie size={22} />
        </div>

      </div>


      {loading ? (

        <div className="flex h-64 items-center justify-center">

          <div className="h-40 w-40 animate-pulse rounded-full border-[24px] border-elevated" />

        </div>

      ) : error ? (

        <div className="flex min-h-48 items-center justify-center text-center text-xs text-muted-text">

          File distribution could not be loaded.

        </div>

      ) : totalFiles === 0 ? (

        <div className="flex min-h-48 flex-col items-center justify-center gap-3">

          <ChartPie
            size={32}
            className="text-muted-text"
          />

          <p className="text-xs text-secondary-text">
            No file distribution available.
          </p>

        </div>

      ) : (

        <>

          <div className="relative mt-4 h-64 min-w-0">

            <ResponsiveContainer
              width="100%"
              height="100%"
            >

              <PieChart>

                <Pie
                  data={distribution}
                  dataKey="count"
                  nameKey="language"
                  cx="50%"
                  cy="50%"
                  innerRadius={65}
                  outerRadius={92}
                  paddingAngle={2}
                  stroke="none"
                  animationDuration={600}
                >

                  {distribution.map((item, index) => (

                    <Cell
                      key={item.language}
                      fill={COLORS[index % COLORS.length]}
                    />

                  ))}

                </Pie>

                <Tooltip
                  content={<DistributionTooltip />}
                />

              </PieChart>

            </ResponsiveContainer>


            <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">

              <span className="text-3xl font-semibold">
                {totalFiles}
              </span>

              <span className="mt-1 text-[11px] text-muted-text">
                Listed files
              </span>

            </div>

          </div>


          <div className="max-h-72 space-y-4 overflow-y-auto pr-1">

            {distribution.map((item, index) => {

              const color = COLORS[
                index % COLORS.length
              ]

              return (
                <div key={item.language}>

                  <div className="mb-2 flex items-center justify-between gap-3">

                    <div className="flex min-w-0 items-center gap-2">

                      <span
                        className="h-2.5 w-2.5 shrink-0 rounded-sm"
                        style={{ backgroundColor: color }}
                      />

                      <span className="truncate text-xs text-secondary-text">
                        {item.language}
                      </span>

                    </div>


                    <div className="flex shrink-0 items-center gap-3">

                      <span className="text-[10px] text-muted-text">
                        {item.count} files
                      </span>

                      <span className="w-12 text-right text-xs font-medium tabular-nums">
                        {item.percentage}%
                      </span>

                    </div>

                  </div>


                  <div className="h-1.5 overflow-hidden rounded-full bg-elevated">

                    <div
                      className="h-full rounded-full"
                      style={{
                        width: `${item.percentage}%`,
                        backgroundColor: color,
                      }}
                    />

                  </div>

                </div>
              )

            })}

          </div>

        </>

      )}


      <p className="mt-5 border-t border-divider pt-3 text-[10px] leading-relaxed text-muted-text">

        Distribution is calculated from listed file counts,
        not lines of code or programming language usage.

      </p>

    </Card>
  )
}
