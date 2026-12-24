import { useMemo, useState } from 'react'

import {
  Layers3,
  Search,
  FileCode2,
  ChevronDown,
  ChevronUp,
} from 'lucide-react'

import {
  Card,
  Input,
  Button,
  Badge,
  EmptyState,
} from '../ui'

import {
  formatOnboardingLabel,
} from '../../utils/onboardingUtils'


export default function TechnologyStack({ profile }) {

  const [search, setSearch] = useState('')

  const [category, setCategory] = useState('all')

  const [expanded, setExpanded] = useState(null)

  const [showAll, setShowAll] = useState(false)


  const technologies = useMemo(

    () => Array.isArray(profile?.technologies)
      ? profile.technologies
      : [],

    [profile]

  )


  const categories = useMemo(

    () => [...new Set(
      technologies.map(item => item.category)
    )].filter(Boolean).sort(),

    [technologies]

  )


  const filtered = useMemo(() => {

    const query = search.trim().toLowerCase()

    return technologies.filter(item => {

      const categoryMatches =

        category === 'all' ||
        item.category === category

      const searchMatches = [

        item.name,

        item.category,

        ...(item.source_files || []),

      ].some(value =>

        String(value ?? '')
          .toLowerCase()
          .includes(query)

      )

      return categoryMatches && searchMatches

    })

  }, [technologies, search, category])


  const visible = showAll
    ? filtered
    : filtered.slice(0, 12)


  if (!profile) return null


  return (

    <Card className="space-y-5">

      <div className="flex items-center gap-3">

        <Layers3
          size={22}
          className="text-lavender"
        />

        <div>

          <h2 className="font-semibold text-primary-text">
            Detected Technology Stack
          </h2>

          <p className="text-sm text-muted-text">
            Technologies identified from static repository evidence.
          </p>

        </div>

      </div>


      <div className="grid gap-3 sm:grid-cols-2">

        <div className="rounded-xl border border-divider p-4">

          <p className="text-xs text-muted-text">
            Primary language
          </p>

          <p className="mt-2 text-lg font-semibold text-primary-text">

            {profile.summary?.primary_language || 'Not detected'}

          </p>

        </div>

        <div className="rounded-xl border border-divider p-4">

          <p className="text-xs text-muted-text">
            Unrecognized packages
          </p>

          <p className="mt-2 text-lg font-semibold text-primary-text">

            {profile.summary?.total_unknown_packages ?? '—'}

          </p>

        </div>

      </div>


      <Input
        placeholder="Search technologies or source files..."
        icon={Search}
        value={search}
        onChange={event => {

          setSearch(event.target.value)

          setShowAll(false)

        }}
      />


      <div className="flex flex-wrap gap-2">

        {['all', ...categories].map(item => (

          <Button
            key={item}
            size="sm"
            variant={
              category === item
                ? 'secondary'
                : 'ghost'
            }
            onClick={() => {

              setCategory(item)

              setShowAll(false)

            }}
          >

            {item === 'all' ? 'All' : item}

          </Button>

        ))}

      </div>


      <div className="grid gap-3 lg:grid-cols-2">

        {visible.map(technology => {

          const isExpanded =
            expanded === technology.name

          return (

            <div
              key={technology.name}
              className="rounded-xl border border-divider bg-workspace/50 p-4"
            >

              <div className="flex items-start justify-between gap-3">

                <div className="min-w-0">

                  <h3 className="break-words font-medium text-primary-text">

                    {technology.name}

                  </h3>

                  <p className="mt-1 text-xs text-muted-text">

                    {technology.category}

                  </p>

                </div>

                <Badge variant="brand">

                  {technology.evidence_count ?? '—'} evidence

                </Badge>

              </div>


              <div className="mt-3 flex flex-wrap gap-2">

                {(technology.source_types || []).map(type => (

                  <Badge key={type}>

                    {formatOnboardingLabel(type)}

                  </Badge>

                ))}

              </div>


              <Button
                variant="ghost"
                size="sm"
                className="mt-3"
                onClick={() =>

                  setExpanded(
                    isExpanded
                      ? null
                      : technology.name
                  )

                }
              >

                {isExpanded
                  ? <ChevronUp size={15} />
                  : <ChevronDown size={15} />}

                {technology.source_file_count ?? '—'} source files

              </Button>


              {isExpanded && (

                <div className="mt-3 max-h-56 space-y-2 overflow-auto border-t border-divider pt-3">

                  {(technology.source_files || []).map(path => (

                    <div
                      key={path}
                      className="flex items-start gap-2 text-xs text-secondary-text"
                    >

                      <FileCode2
                        size={14}
                        className="shrink-0 text-lavender"
                      />

                      <span className="break-all">

                        {path}

                      </span>

                    </div>

                  ))}

                </div>

              )}

            </div>

          )

        })}

      </div>


      {!filtered.length && (

        <EmptyState
          icon={Layers3}
          title="No matching technologies"
          description="No detected technologies match the current filters."
        />

      )}


      <div className="flex items-center justify-between gap-3">

        <span className="text-xs text-muted-text">

          Showing {visible.length} of {filtered.length} technologies

        </span>

        {filtered.length > 12 && (

          <Button
            variant="ghost"
            size="sm"
            onClick={() => setShowAll(value => !value)}
          >

            {showAll ? 'Show less' : 'Show all'}

          </Button>

        )}

      </div>


      {Boolean(profile.unknown_packages?.length) && (

        <details className="rounded-xl border border-divider p-4">

          <summary className="cursor-pointer text-sm text-secondary-text">

            Unrecognized packages ({profile.unknown_packages.length})

          </summary>

          <div className="mt-3 flex max-h-48 flex-wrap gap-2 overflow-auto">

            {profile.unknown_packages.map((item, index) => (

              <Badge key={`${item.ecosystem}-${item.package_name}-${index}`}>

                {item.package_name} · {item.ecosystem}

              </Badge>

            ))}

          </div>

        </details>

      )}

      <p className="text-xs text-muted-text">

        Detection evidence does not establish runtime usage
        or installed dependency versions.

      </p>

    </Card>

  )

}