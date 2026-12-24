import {
  GitCommit,
  Users,
  FileCode2,
  GitBranch,
  Plus,
  Minus,
} from 'lucide-react'

import {
  Card,
  Badge,
  Alert,
} from '../ui'

import {
  formatMemoryNumber,
  formatMemoryDate,
} from '../../utils/memoryUtils'


function MemoryStat({
  icon: Icon,
  label,
  value,
  color,
}) {

  return (

    <Card className="min-w-0 p-4">

      <Icon
        size={20}
        style={{ color }}
      />

      <p className="mt-3 text-2xl font-semibold tabular-nums">

        {formatMemoryNumber(value)}

      </p>

      <p className="mt-1 text-[11px] text-secondary-text">

        {label}

      </p>

    </Card>

  )

}


export default function MemoryOverview({
  history,
  analytics,
}) {

  const snapshotVerified =
    analytics?.snapshot_verified ??
    history?.snapshot_verified

  const branch =
    analytics?.branch ||
    history?.branch ||
    'Unknown'

  const stats = [

    {
      icon: GitCommit,
      label: 'Analyzed commits',
      value: analytics?.total_analyzed_commits,
      color: '#b6a1ff',
    },

    {
      icon: Users,
      label: 'Contributors',
      value: analytics?.total_contributors,
      color: '#60a5fa',
    },

    {
      icon: FileCode2,
      label: 'Unique changed files',
      value: analytics?.total_unique_changed_files,
      color: '#fbbf24',
    },

    {
      icon: Plus,
      label: 'Line insertions',
      value: analytics?.total_insertions,
      color: '#57d6ad',
    },

    {
      icon: Minus,
      label: 'Line deletions',
      value: analytics?.total_deletions,
      color: '#f87171',
    },

  ]


  return (

    <section className="space-y-4">

      <Card>

        <div className="flex flex-wrap items-center justify-between gap-3">

          <div className="flex items-center gap-3">

            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand/10 text-lavender">

              <GitBranch size={21} />

            </div>

            <div>

              <h2 className="text-sm font-semibold">

                Repository history

              </h2>

              <p className="mt-1 text-xs text-secondary-text">

                Branch: {branch}

              </p>

            </div>

          </div>

          <Badge
            variant={
              snapshotVerified === true
                ? 'success'
                : 'warning'
            }
          >

            {snapshotVerified === true
              ? 'Snapshot verified'
              : 'Snapshot not verified'}

          </Badge>

        </div>


        <div className="mt-4 grid gap-3 sm:grid-cols-2">

          <div className="rounded-xl border border-divider bg-void p-3">

            <p className="text-[10px] text-muted-text">

              Oldest analyzed commit

            </p>

            <p className="mt-2 text-xs">

              {formatMemoryDate(
                analytics?.oldest_analyzed_commit?.date
              )}

            </p>

          </div>


          <div className="rounded-xl border border-divider bg-void p-3">

            <p className="text-[10px] text-muted-text">

              Latest analyzed commit

            </p>

            <p className="mt-2 text-xs">

              {formatMemoryDate(
                analytics?.latest_commit?.date
              )}

            </p>

          </div>

        </div>

      </Card>


      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-5">

        {stats.map(stat => (

          <MemoryStat
            key={stat.label}
            {...stat}
          />

        ))}

      </div>


      {snapshotVerified !== true && (

        <Alert
          variant="warning"
          title="Source revision not verified"
        >

          Stored Git history has not been verified
          against the exact indexed source revision.
          Historical changes may not match the current
          repository snapshot.

        </Alert>

      )}


      <p className="text-[10px] leading-relaxed text-muted-text">

        Statistics represent the selected range of stored
        commits, not necessarily the complete repository history.

      </p>

    </section>

  )

}