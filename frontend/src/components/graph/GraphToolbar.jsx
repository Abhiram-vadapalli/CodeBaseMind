
import {
  Search,
  RefreshCw,
  Maximize,
  RotateCcw,
  Braces,
  X,
} from 'lucide-react'

import {
  Button,
  Input,
} from '../ui'


const RELATIONSHIPS = [

  {
    id: 'imports',
    label: 'Imports',
    color: '#9472f5',
  },

  {
    id: 'defines',
    label: 'Defines',
    color: '#60a5fa',
  },

  {
    id: 'calls',
    label: 'Calls',
    color: '#57d6ad',
  },

]


export default function GraphToolbar({

  search,

  onSearchChange,

  showFunctions,

  onToggleFunctions,

  relationships,

  onToggleRelationship,

  onFitView,

  onResetLayout,

  onRegenerate,

  generating = false,

  visibleNodes = 0,

  visibleEdges = 0,

  totalNodes = 0,

}) {

  return (

    <div className="shrink-0 space-y-3 border-b border-divider bg-panel p-3">

      {/* Search and graph actions */}

      <div className="flex flex-wrap items-center gap-2">

        <div className="min-w-44 flex-1">

          <Input
            icon={Search}
            value={search}
            onChange={(event) =>
              onSearchChange(event.target.value)
            }
            placeholder="Search files or functions..."
            aria-label="Search dependency graph"
            disabled={generating}
          />

        </div>


        {search && (

          <Button
            size="icon"
            variant="ghost"
            aria-label="Clear graph search"
            title="Clear search"
            onClick={() => onSearchChange('')}
          >

            <X size={16} />

          </Button>

        )}


        <Button
          size="icon"
          variant="outline"
          title="Fit graph to screen"
          aria-label="Fit graph to screen"
          onClick={onFitView}
          disabled={generating || visibleNodes === 0}
        >

          <Maximize size={16} />

        </Button>


        <Button
          size="icon"
          variant="outline"
          title="Reset node positions"
          aria-label="Reset node positions"
          onClick={onResetLayout}
          disabled={generating || visibleNodes === 0}
        >

          <RotateCcw size={16} />

        </Button>


        <Button
          size="sm"
          variant="outline"
          icon={RefreshCw}
          loading={generating}
          onClick={onRegenerate}
        >

          Regenerate

        </Button>

      </div>


      {/* Graph filters */}

      <div className="flex flex-wrap items-center gap-2">

        <button
          type="button"
          aria-pressed={showFunctions}
          disabled={generating}
          onClick={onToggleFunctions}
          className={`flex items-center gap-2 rounded-lg border px-3 py-2 text-[11px] transition-colors ${
            showFunctions
              ? 'border-brand/30 bg-brand/10 text-lavender'
              : 'border-divider text-muted-text'
          }`}
        >

          <Braces size={14} />

          Functions

        </button>


        <div className="hidden h-5 w-px bg-divider sm:block" />


        {RELATIONSHIPS.map((relationship) => {

          const active = relationships.includes(
            relationship.id
          )


          return (

            <button
              key={relationship.id}
              type="button"
              aria-pressed={active}
              disabled={generating}
              onClick={() =>
                onToggleRelationship(
                  relationship.id
                )
              }
              className={`flex items-center gap-2 rounded-lg border px-3 py-2 text-[11px] transition-colors ${
                active
                  ? 'border-divider bg-elevated text-primary-text'
                  : 'border-divider text-muted-text opacity-50'
              }`}
            >

              <span
                className="h-2 w-2 rounded-full"
                style={{
                  backgroundColor:
                    relationship.color,
                }}
              />

              {relationship.label}

            </button>

          )

        })}


        <div className="ml-auto text-[10px] text-muted-text">

          {visibleNodes} / {totalNodes} nodes

          <span className="mx-1.5">·</span>

          {visibleEdges} edges

        </div>

      </div>

    </div>

  )

}
