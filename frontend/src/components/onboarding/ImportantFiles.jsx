import { useMemo, useState } from 'react'

import {
  BookOpen,
  FileCode2,
  Search,
  Sparkles,
  Clock3,
  Copy,
} from 'lucide-react'

import { toast } from 'sonner'

import {
  Card,
  Button,
  Badge,
  Input,
  EmptyState,
} from '../ui'

import {
  formatLearningMinutes,
  formatOnboardingLabel,
} from '../../utils/onboardingUtils'


const PRIORITIES = [

  'essential',

  'recommended',

  'supporting',

  'optional',

]


const PRIORITY_VARIANTS = {

  essential: 'danger',

  recommended: 'warning',

  supporting: 'info',

  optional: 'default',

}


export default function ImportantFiles({

  profile,

  onExplainFile,

}) {

  const [search, setSearch] = useState('')

  const [priority, setPriority] = useState('all')

  const [showAll, setShowAll] = useState(false)


  const files = useMemo(() => {

    const groups = profile?.grouped_files || {}

    const priorityMap = new Map()

    for (const level of PRIORITIES) {

      const items = Array.isArray(groups[level])
        ? groups[level]
        : []

      for (const item of items) {

        priorityMap.set(item.file_path, level)

      }

    }

    const recommendations = Array.isArray(
      profile?.recommendations
    )
      ? profile.recommendations
      : []

    return recommendations.map(item => ({

      ...item,

      displayPriority:
        priorityMap.get(item.file_path) || 'unclassified',

    }))

  }, [profile])


  const filtered = useMemo(() => {

    const query = search.trim().toLowerCase()

    return files.filter(file => (

      (
        priority === 'all' ||
        file.displayPriority === priority
      )

      &&

      String(file.file_path ?? '')
        .toLowerCase()
        .includes(query)

    ))

  }, [files, search, priority])


  const visible = showAll
    ? filtered
    : filtered.slice(0, 10)


  async function copyPath(path) {

    try {

      await navigator.clipboard.writeText(path)

      toast.success('File path copied.')

    } catch {

      toast.error('Unable to copy file path.')

    }

  }


  if (!profile) return null


  return (

    <Card className="space-y-5">

      <div className="flex items-center gap-3">

        <BookOpen
          size={22}
          className="text-lavender"
        />

        <div>

          <h2 className="font-semibold text-primary-text">
            Important Files
          </h2>

          <p className="text-sm text-muted-text">
            Discover which repository files deserve attention first.
          </p>

        </div>

      </div>


      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">

        {PRIORITIES.map(level => {

          const summaryKey = `total_${level}_files`

          return (

            <div
              key={level}
              className="rounded-xl border border-divider p-3"
            >

              <Badge variant={PRIORITY_VARIANTS[level]}>

                {formatOnboardingLabel(level)}

              </Badge>

              <p className="mt-3 text-xl font-semibold text-primary-text">

                {profile.summary?.[summaryKey] ?? '—'}

              </p>

            </div>

          )

        })}

      </div>


      <Input
        placeholder="Search recommended files..."
        icon={Search}
        value={search}
        onChange={event => {

          setSearch(event.target.value)

          setShowAll(false)

        }}
      />


      <div className="flex flex-wrap gap-2">

        {['all', ...PRIORITIES].map(level => (

          <Button
            key={level}
            size="sm"
            variant={
              priority === level
                ? 'secondary'
                : 'ghost'
            }
            onClick={() => {

              setPriority(level)

              setShowAll(false)

            }}
          >

            {formatOnboardingLabel(level)}

          </Button>

        ))}

      </div>


      <div className="space-y-3">

        {visible.map((file, index) => (

          <div
            key={`${file.file_path}-${index}`}
            className="rounded-xl border border-divider bg-workspace/50 p-4"
          >

            <div className="flex items-start gap-3">

              <FileCode2
                size={20}
                className="mt-1 shrink-0 text-lavender"
              />

              <div className="min-w-0 flex-1">

                <p className="break-all text-sm font-medium text-primary-text">

                  {file.file_path}

                </p>

                <div className="mt-2 flex flex-wrap items-center gap-2">

                  <Badge
                    variant={
                      PRIORITY_VARIANTS[file.displayPriority]
                      || 'default'
                    }
                  >

                    {formatOnboardingLabel(file.displayPriority)}

                  </Badge>

                  <span className="flex items-center gap-1 text-xs text-muted-text">

                    <Clock3 size={13} />

                    {formatLearningMinutes(
                      file.estimated_review_minutes
                    )}

                  </span>

                </div>

              </div>

              <div className="flex shrink-0 gap-1">

                <Button
                  variant="ghost"
                  size="icon"
                  title="Copy file path"
                  aria-label="Copy file path"
                  onClick={() => copyPath(file.file_path)}
                >

                  <Copy size={15} />

                </Button>

                {onExplainFile && (

                  <Button
                    variant="ghost"
                    size="icon"
                    title="Explain file with AI"
                    aria-label="Explain file with AI"
                    onClick={() => onExplainFile(file.file_path)}
                  >

                    <Sparkles size={16} />

                  </Button>

                )}

              </div>

            </div>

          </div>

        ))}

      </div>


      {!filtered.length && (

        <EmptyState
          icon={BookOpen}
          title="No matching files"
          description="No recommended files match the selected filters."
        />

      )}


      <div className="flex items-center justify-between">

        <p className="text-xs text-muted-text">

          Showing {visible.length} of {filtered.length} recommendations

        </p>

        {filtered.length > 10 && (

          <Button
            variant="ghost"
            size="sm"
            onClick={() => setShowAll(value => !value)}
          >

            {showAll ? 'Show less' : 'Show all'}

          </Button>

        )}

      </div>


      <p className="text-xs text-muted-text">

        This is the general file recommendation order.
        Dependency-aware and personalized reading sequences
        are provided by the learning path engine.

      </p>

    </Card>

  )

}