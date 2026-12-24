import { useMemo } from 'react'

import {
  ResponsiveContainer,
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  PieChart,
  Pie,
  Cell,
} from 'recharts'

import {
  Activity,
  Users,
  FileCode2,
  GitCommit,
} from 'lucide-react'

import {
  Card,
  Badge,
} from '../ui'

import {
  getMonthlyActivity,
} from '../../utils/memoryUtils'


const COLORS = [

  '#9472f5',

  '#60a5fa',

  '#57d6ad',

  '#fbbf24',

  '#f87171',

  '#c084fc',

]


const TOOLTIP_STYLE = {

  backgroundColor: '#15151f',

  border: '1px solid #29293a',

  borderRadius: '10px',

  fontSize: '11px',

  color: '#e7e8f3',

}


function ChartHeader({
  icon: Icon,
  title,
  description,
}) {

  return (

    <div className="mb-5">

      <div className="flex items-center gap-2">

        <Icon
          size={18}
          className="text-lavender"
        />

        <h2 className="text-sm font-semibold">

          {title}

        </h2>

      </div>

      <p className="mt-1 text-xs text-secondary-text">

        {description}

      </p>

    </div>

  )

}


function NoChartData() {

  return (

    <div className="flex h-52 items-center justify-center text-xs text-muted-text">

      No analytics data available.

    </div>

  )

}


export default function HistoryAnalytics({
  analytics,
}) {

  const monthlyActivity = useMemo(

    () => getMonthlyActivity(analytics),

    [analytics]

  )


  const contributors = useMemo(

    () => (analytics?.contributors || []).slice(0, 10),

    [analytics]

  )


  const changedFiles = useMemo(

    () => analytics?.most_changed_files || [],

    [analytics]

  )


  const changeTypes = useMemo(

    () => Object.entries(
      analytics?.change_type_distribution || {}
    ).map(([name, value]) => ({

      name,

      value,

    })),

    [analytics]

  )


  if (!analytics) return null


  const maxFileChanges = Math.max(

    1,

    ...changedFiles.map(file => file.change_count)

  )


  return (

    <section className="grid min-w-0 items-start gap-5 xl:grid-cols-2">

      {/* Monthly commit activity */}

      <Card className="min-w-0 xl:col-span-2">

        <ChartHeader
          icon={Activity}
          title="Monthly commit activity"
          description="Commit activity within the analyzed stored history."
        />


        {monthlyActivity.length > 0 ? (

          <div className="h-[280px] min-w-0">

            <ResponsiveContainer width="100%" height="100%">

              <AreaChart
                data={monthlyActivity}
                margin={{
                  top: 10,
                  right: 10,
                  bottom: 0,
                  left: -15,
                }}
              >

                <defs>

                  <linearGradient
                    id="memoryActivityGradient"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >

                    <stop
                      offset="5%"
                      stopColor="#9472f5"
                      stopOpacity={0.4}
                    />

                    <stop
                      offset="95%"
                      stopColor="#9472f5"
                      stopOpacity={0}
                    />

                  </linearGradient>

                </defs>


                <CartesianGrid
                  stroke="#29293a"
                  strokeDasharray="3 3"
                  vertical={false}
                />


                <XAxis
                  dataKey="month"
                  tick={{
                    fill: '#a2a2b7',
                    fontSize: 10,
                  }}
                  axisLine={false}
                  tickLine={false}
                />


                <YAxis
                  allowDecimals={false}
                  tick={{
                    fill: '#a2a2b7',
                    fontSize: 10,
                  }}
                  axisLine={false}
                  tickLine={false}
                />


                <Tooltip
                  contentStyle={TOOLTIP_STYLE}
                  itemStyle={{ color: '#b6a1ff' }}
                />


                <Area
                  type="linear"
                  dataKey="commits"
                  name="Commits"
                  stroke="#9472f5"
                  strokeWidth={2}
                  fill="url(#memoryActivityGradient)"
                  dot={{ r: 3, fill: '#9472f5' }}
                />

              </AreaChart>

            </ResponsiveContainer>

          </div>

        ) : (

          <NoChartData />

        )}

      </Card>


      {/* Contributor activity */}

      <Card className="min-w-0">

        <ChartHeader
          icon={Users}
          title="Contributor activity"
          description="Top 10 authors by analyzed commit count."
        />


        {contributors.length > 0 ? (

          <div className="h-[280px] min-w-0">

            <ResponsiveContainer width="100%" height="100%">

              <BarChart
                data={contributors}
                layout="vertical"
                margin={{
                  top: 5,
                  right: 15,
                  bottom: 5,
                  left: 5,
                }}
              >

                <CartesianGrid
                  stroke="#29293a"
                  strokeDasharray="3 3"
                  horizontal={false}
                />


                <XAxis
                  type="number"
                  allowDecimals={false}
                  tick={{
                    fill: '#a2a2b7',
                    fontSize: 10,
                  }}
                  axisLine={false}
                  tickLine={false}
                />


                <YAxis
                  type="category"
                  dataKey="author"
                  width={95}
                  tick={{
                    fill: '#a2a2b7',
                    fontSize: 10,
                  }}
                  axisLine={false}
                  tickLine={false}
                />


                <Tooltip
                  contentStyle={TOOLTIP_STYLE}
                  itemStyle={{ color: '#b6a1ff' }}
                  cursor={{ fill: '#1b1b28' }}
                />


                <Bar
                  dataKey="commit_count"
                  name="Commits"
                  fill="#9472f5"
                  radius={[0, 5, 5, 0]}
                  maxBarSize={25}
                />

              </BarChart>

            </ResponsiveContainer>

          </div>

        ) : (

          <NoChartData />

        )}

      </Card>


      {/* Change distribution */}

      <Card className="min-w-0">

        <ChartHeader
          icon={GitCommit}
          title="Change type distribution"
          description="File change records grouped by change type."
        />


        {changeTypes.length > 0 ? (

          <>

            <div className="h-[220px] min-w-0">

              <ResponsiveContainer width="100%" height="100%">

                <PieChart>

                  <Pie
                    data={changeTypes}
                    dataKey="value"
                    nameKey="name"
                    innerRadius={55}
                    outerRadius={85}
                    paddingAngle={3}
                    stroke="none"
                  >

                    {changeTypes.map((entry, index) => (

                      <Cell
                        key={entry.name}
                        fill={COLORS[index % COLORS.length]}
                      />

                    ))}

                  </Pie>

                  <Tooltip
                    contentStyle={TOOLTIP_STYLE}
                    itemStyle={{ color: '#e7e8f3' }}
                  />

                </PieChart>

              </ResponsiveContainer>

            </div>


            <div className="flex flex-wrap justify-center gap-3">

              {changeTypes.map((item, index) => (

                <div
                  key={item.name}
                  className="flex items-center gap-2 text-[11px]"
                >

                  <span
                    className="h-2 w-2 rounded-full"
                    style={{
                      backgroundColor:
                        COLORS[index % COLORS.length],
                    }}
                  />

                  <span className="text-secondary-text">

                    {item.name}

                  </span>

                  <span className="font-medium">

                    {item.value}

                  </span>

                </div>

              ))}

            </div>

          </>

        ) : (

          <NoChartData />

        )}

      </Card>


      {/* Most changed files */}

      <Card className="min-w-0 xl:col-span-2">

        <ChartHeader
          icon={FileCode2}
          title="Most frequently changed files"
          description="Files with the highest number of recorded changes."
        />


        <div className="space-y-4">

          {changedFiles.map((file, index) => (

            <div key={file.file_path}>

              <div className="mb-2 flex min-w-0 items-center gap-3">

                <span className="shrink-0 text-xs text-muted-text">

                  {String(index + 1).padStart(2, '0')}

                </span>

                <p className="min-w-0 flex-1 break-all font-mono text-xs">

                  {file.file_path}

                </p>

                <Badge variant="brand">

                  {file.change_count} changes

                </Badge>

              </div>


              <div className="h-2 overflow-hidden rounded-full bg-elevated">

                <div
                  className="h-full rounded-full bg-brand"
                  style={{
                    width: `${file.change_count / maxFileChanges * 100}%`,
                  }}
                />

              </div>

            </div>

          ))}


          {changedFiles.length === 0 && (

            <NoChartData />

          )}

        </div>


        <p className="mt-5 text-[10px] text-muted-text">

          Frequently changed files are not necessarily
          defective or architecturally important.

        </p>

      </Card>

    </section>

  )

}