import {
  useState,
  useMemo,
} from 'react'

import {
  Search,
  FileCode2,
  Braces,
  Network,
  Copy,
  ChevronLeft,
  ChevronRight,
  Focus,
} from 'lucide-react'

import { toast } from 'sonner'

import {
  Card,
  Input,
  Button,
  Badge,
} from '../ui'


const PAGE_SIZE = 15

const FILTERS = [
  { value: 'all', label: 'All affected' },
  { value: 'direct', label: 'Direct' },
  { value: 'indirect', label: 'Indirect' },
]


export default function AffectedComponents({
  analytics,
  onViewNode,
}) {

  const [search, setSearch] = useState('')

  const [filter, setFilter] = useState('all')

  const [page, setPage] = useState(0)

  const components = analytics.components


  // ----------------------------------------
  // Search and filter components
  // ----------------------------------------

  const filteredComponents = useMemo(() => {

    const query = search.trim().toLowerCase()

    return components.filter(item => {

      if (
        filter !== 'all' &&
        item.impactType !== filter
      ) {
        return false
      }

      return [
        item.id,
        item.name,
        item.filePath,
        item.nodeType,
      ]
        .filter(Boolean)
        .join(' ')
        .toLowerCase()
        .includes(query)

    })

  }, [components, search, filter])


  // ----------------------------------------
  // Pagination
  // ----------------------------------------

  const totalPages = Math.max(
    1,
    Math.ceil(
      filteredComponents.length / PAGE_SIZE
    )
  )

  const currentPage = Math.min(
    page,
    totalPages - 1
  )

  const visibleComponents = filteredComponents.slice(
    currentPage * PAGE_SIZE,
    (currentPage + 1) * PAGE_SIZE
  )


  // ----------------------------------------
  // Copy node ID
  // ----------------------------------------

  const handleCopy = async value => {

    try {

      await navigator.clipboard.writeText(value)

      toast.success('Node ID copied.')

    } catch {

      toast.error('Unable to copy node ID.')

    }

  }


  return (

    <Card className="min-w-0">

      {/* Component header */}

      <div className="flex flex-wrap items-center justify-between gap-3">

        <div>

          <h2 className="text-sm font-semibold">
            Affected components
          </h2>

          <p className="mt-1 text-xs text-secondary-text">
            Components identified through dependency traversal.
          </p>

        </div>

        <Badge variant="brand">
          {analytics.totalAffected} nodes
        </Badge>

      </div>


      {/* Search and filters */}

      <div className="mt-5 space-y-3">

        <Input
          icon={Search}
          value={search}
          placeholder="Search affected components..."
          onChange={event => {
            setSearch(event.target.value)
            setPage(0)
          }}
        />

        <div className="flex flex-wrap gap-2">

          {FILTERS.map(item => (

            <Button
              key={item.value}
              size="sm"
              variant={
                filter === item.value
                  ? 'primary'
                  : 'outline'
              }
              onClick={() => {
                setFilter(item.value)
                setPage(0)
              }}
            >
              {item.label}
            </Button>

          ))}

        </div>

      </div>


      {/* Affected component list */}

      <div className="mt-5 space-y-2">

        {visibleComponents.map(item => {

          const Icon =
            item.nodeType === 'function'
              ? Braces
              : item.nodeType === 'file'
                ? FileCode2
                : Network

          const isDirect =
            item.impactType === 'direct'

          const impactColor = isDirect
            ? '#60a5fa'
            : '#fbbf24'

          return (

            <div
              key={item.id}
              className="flex min-w-0 items-start gap-3 rounded-xl border border-divider bg-void p-3 transition-colors hover:border-brand/40"
            >

              {/* Component icon */}

              <div
                className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg"
                style={{
                  color: impactColor,
                  backgroundColor: `${impactColor}15`,
                }}
              >
                <Icon size={19} />
              </div>


              {/* Component information */}

              <div className="min-w-0 flex-1">

                <div className="flex flex-wrap items-center gap-2">

                  <p
                    className="break-all text-xs font-semibold text-primary-text"
                    title={item.id}
                  >
                    {item.name || item.id}
                  </p>

                  <Badge
                    variant={
                      isDirect
                        ? 'info'
                        : 'warning'
                    }
                  >
                    {isDirect
                      ? 'Direct impact'
                      : 'Indirect impact'}
                  </Badge>

                </div>


                {/* File path */}

                {item.filePath && (

                  <p
                    className="mt-2 break-all font-mono text-[10px] text-secondary-text"
                    title={item.filePath}
                  >
                    {item.filePath}
                  </p>

                )}


                {/* Node metadata */}

                <div className="mt-2 flex flex-wrap items-center gap-2">

                  <Badge variant="default">

                    {item.nodeType === 'function'
                      ? 'Function'
                      : item.nodeType === 'file'
                        ? 'Source file'
                        : 'Unknown node'}

                  </Badge>


                  {item.line != null && (

                    <span className="text-[10px] text-muted-text">
                      Line {item.line}
                    </span>

                  )}


                  {analytics.graphConsistent &&
                    item.path?.distance != null && (

                      <span className="text-[10px] text-muted-text">

                        {item.path.distance}

                        {item.path.distance === 1
                          ? ' dependency hop'
                          : ' dependency hops'}

                      </span>

                    )}

                </div>

              </div>


              {/* Component actions */}

              <div className="flex shrink-0 items-center gap-1">

                {onViewNode &&
                  analytics.graphConsistent && (

                    <Button
                      size="icon"
                      variant="ghost"
                      aria-label={`Locate ${item.name || item.id} in dependency graph`}
                      title="Locate in dependency graph"
                      onClick={() => onViewNode(item.id)}
                    >
                      <Focus size={16} />
                    </Button>

                  )}


                <Button
                  size="icon"
                  variant="ghost"
                  aria-label="Copy node ID"
                  title="Copy node ID"
                  onClick={() => handleCopy(item.id)}
                >
                  <Copy size={15} />
                </Button>

              </div>

            </div>

          )

        })}


        {/* Empty state */}

        {visibleComponents.length === 0 && (

          <div className="py-10 text-center">

            <Network
              size={30}
              className="mx-auto text-muted-text"
            />

            <p className="mt-3 text-xs text-secondary-text">

              {components.length === 0
                ? 'No affected components were detected.'
                : 'No matching affected components.'}

            </p>

            {components.length === 0 && (

              <p className="mx-auto mt-2 max-w-xs text-[10px] leading-relaxed text-muted-text">
                This does not guarantee that the proposed
                change is safe. Static dependency analysis
                may not detect every relationship.
              </p>

            )}

          </div>

        )}

      </div>


      {/* Pagination controls */}

      <div className="mt-5 flex flex-wrap items-center justify-between gap-3">

        <span className="text-[11px] text-muted-text">
          {filteredComponents.length} matching components
        </span>

        <div className="flex items-center gap-2">

          <Button
            size="icon"
            variant="outline"
            aria-label="Previous page"
            disabled={currentPage === 0}
            onClick={() => setPage(currentPage - 1)}
          >
            <ChevronLeft size={16} />
          </Button>

          <span className="text-xs tabular-nums">
            {currentPage + 1} / {totalPages}
          </span>

          <Button
            size="icon"
            variant="outline"
            aria-label="Next page"
            disabled={currentPage >= totalPages - 1}
            onClick={() => setPage(currentPage + 1)}
          >
            <ChevronRight size={16} />
          </Button>

        </div>

      </div>

    </Card>

  )

}