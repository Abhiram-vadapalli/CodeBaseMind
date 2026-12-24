
import { useMemo, useState } from 'react'

import {
  Search,
  FileCode2,
  Braces,
  Notebook,
  Check,
  X,
  Network,
} from 'lucide-react'

import {
  Input,
  Button,
  Badge,
} from '../ui'


const FILTERS = [
  { value: 'all', label: 'All nodes' },
  { value: 'file', label: 'Files' },
  { value: 'function', label: 'Functions' },
]


function getNodeIcon(node) {

  if (node.node_type === 'function') {
    return Braces
  }

  if (node.id?.endsWith('.ipynb')) {
    return Notebook
  }

  return FileCode2

}


function getNodeName(node) {

  return node.name ||
    node.id?.split('/').pop() ||
    'Unknown node'

}


export default function ImpactTargetSelector({

  nodes = [],

  value = '',

  onChange,

  disabled = false,

}) {

  const [search, setSearch] = useState('')

  const [filter, setFilter] = useState('all')


  const selectedNode = useMemo(

    () => nodes.find(node => node.id === value),

    [nodes, value]

  )


  const filteredNodes = useMemo(() => {

    const query = search.trim().toLowerCase()

    return nodes

      .filter(node => {

        if (
          filter !== 'all' &&
          node.node_type !== filter
        ) {
          return false
        }

        if (!query) return true

        const searchableText = [

          node.id,

          node.name,

          node.file_path,

          node.node_type,

        ]

          .filter(Boolean)

          .join(' ')

          .toLowerCase()

        return searchableText.includes(query)

      })

      .sort((a, b) => {

        if (a.node_type !== b.node_type) {

          if (a.node_type === 'file') return -1

          if (b.node_type === 'file') return 1

        }

        return getNodeName(a).localeCompare(
          getNodeName(b)
        )

      })

  }, [nodes, search, filter])


  const visibleNodes = filteredNodes.slice(0, 100)


  const SelectedIcon = selectedNode
    ? getNodeIcon(selectedNode)
    : FileCode2


  return (

    <div className="space-y-3">

      <div>

        <label className="text-xs font-medium">

          Target file or function

        </label>

        <p className="mt-1 text-[11px] text-secondary-text">

          Select the component you intend to modify.

        </p>

      </div>


      {/* Selected target */}

      {selectedNode && (

        <div className="flex items-start gap-3 rounded-xl border border-brand/40 bg-brand/10 p-3">

          <div className="rounded-lg bg-brand/15 p-2 text-lavender">

            <SelectedIcon size={18} />

          </div>


          <div className="min-w-0 flex-1">

            <p className="break-all text-xs font-semibold text-lavender">

              {getNodeName(selectedNode)}

            </p>


            <p className="mt-1 break-all font-mono text-[10px] text-secondary-text">

              {selectedNode.file_path || selectedNode.id}

            </p>


            <div className="mt-2 flex flex-wrap gap-2">

              <Badge variant="brand">

                {selectedNode.node_type}

              </Badge>


              {selectedNode.line != null && (

                <Badge variant="default">

                  Line {selectedNode.line}

                </Badge>

              )}

            </div>

          </div>


          <Button
            size="icon"
            variant="ghost"
            disabled={disabled}
            aria-label="Clear selected target"
            onClick={() => onChange('')}
          >

            <X size={15} />

          </Button>

        </div>

      )}


      {/* Search */}

      <Input
        icon={Search}
        value={search}
        disabled={disabled}
        placeholder="Search files or functions..."
        aria-label="Search target nodes"
        onChange={event => setSearch(event.target.value)}
      />


      {/* Node type filters */}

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
            disabled={disabled}
            onClick={() => setFilter(item.value)}
          >

            {item.label}

          </Button>

        ))}

      </div>


      {/* Available targets */}

      <div className="max-h-[300px] overflow-y-auto rounded-xl border border-divider bg-void p-2">

        {visibleNodes.length > 0 ? (

          <div className="space-y-1">

            {visibleNodes.map(node => {

              const Icon = getNodeIcon(node)

              const selected = node.id === value


              return (

                <button
                  key={node.id}
                  type="button"
                  disabled={disabled}
                  aria-pressed={selected}
                  onClick={() => onChange(node.id)}
                  className={`flex w-full items-center gap-3 rounded-lg border p-3 text-left transition-colors disabled:opacity-50 ${
                    selected
                      ? 'border-brand/40 bg-brand/10'
                      : 'border-transparent hover:bg-elevated'
                  }`}
                >

                  <Icon
                    size={17}
                    className="shrink-0 text-lavender"
                  />


                  <div className="min-w-0 flex-1">

                    <p className="truncate text-xs font-medium">

                      {getNodeName(node)}

                    </p>


                    <p className="mt-1 truncate font-mono text-[10px] text-muted-text">

                      {node.file_path || node.id}

                    </p>

                  </div>


                  {selected ? (

                    <Check
                      size={16}
                      className="shrink-0 text-success"
                    />

                  ) : (

                    <span className="shrink-0 text-[10px] text-muted-text">

                      {node.node_type}

                    </span>

                  )}

                </button>

              )

            })}

          </div>

        ) : (

          <div className="flex flex-col items-center py-10 text-center">

            <Network
              size={28}
              className="text-muted-text"
            />


            <p className="mt-3 text-xs font-medium">

              No matching nodes

            </p>


            <p className="mt-1 text-[11px] text-secondary-text">

              Try a different search or filter.

            </p>

          </div>

        )}

      </div>


      <p className="text-[10px] text-muted-text">

        Showing {visibleNodes.length} of {filteredNodes.length} matching nodes

        {filteredNodes.length > 100 &&
          '. Refine your search to find more.'}

      </p>

    </div>

  )

}
