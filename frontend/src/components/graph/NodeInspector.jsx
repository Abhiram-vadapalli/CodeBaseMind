
import { useState } from 'react'

import {
  FileCode2,
  Braces,
  Notebook,
  ArrowDownLeft,
  ArrowUpRight,
  GitBranch,
  Network,
  Copy,
  X,
  ChevronRight,
  Focus,
  Sparkles
} from 'lucide-react'

import { toast } from 'sonner'

import {
  Card,
  Badge,
  Button,
} from '../ui'


const RELATIONSHIP_CONFIG = {
  imports: {
    label: 'Imports',
    color: '#9472f5',
  },
  defines: {
    label: 'Defines',
    color: '#60a5fa',
  },
  calls: {
    label: 'Calls',
    color: '#57d6ad',
  },
}


function getNodeName(node) {
  return node?.name ||
    String(node?.id || '')
      .replace(/\\/g, '/')
      .split('/')
      .pop()
}


function getNodeIcon(node) {
  if (node?.node_type === 'function') {
    return Braces
  }

  if (node?.id?.endsWith('.ipynb')) {
    return Notebook
  }

  return FileCode2
}


function RelationshipBadge({ relationship }) {

  const config = RELATIONSHIP_CONFIG[relationship] || {
    label: relationship || 'Unknown',
    color: '#85859b',
  }

  return (
    <span
      className="inline-flex items-center gap-1.5 rounded-md border px-2 py-1 text-[10px]"
      style={{
        color: config.color,
        backgroundColor: `${config.color}10`,
        borderColor: `${config.color}30`,
      }}
    >
      <span
        className="h-1.5 w-1.5 rounded-full"
        style={{ backgroundColor: config.color }}
      />

      {config.label}
    </span>
  )
}


// ----------------------------------------
// Individual connected node
// ----------------------------------------

function ConnectionItem({
  connection,
  onSelectNode,
}) {

  const node = connection.node

  if (!node) return null

  const Icon = getNodeIcon(node)

  return (
    <button
      type="button"
      onClick={() => onSelectNode(node.id)}
      title={node.id}
      className="w-full rounded-xl border border-divider bg-void p-3 text-left transition-colors hover:border-brand/50 hover:bg-brand/5"
    >

      <div className="flex items-start gap-3">

        <div className="rounded-lg bg-brand/10 p-2 text-lavender">
          <Icon size={16} />
        </div>

        <div className="min-w-0 flex-1">

          <p className="break-all text-xs font-medium">
            {getNodeName(node)}
          </p>

          <p className="mt-1 break-all font-mono text-[10px] text-muted-text">
            {node.file_path || node.id}
          </p>

          <div className="mt-2 flex flex-wrap items-center gap-2">

            <RelationshipBadge
              relationship={connection.relationship}
            />

            {connection.line != null && (
              <span className="text-[10px] text-muted-text">
                Reference line {connection.line}
              </span>
            )}

          </div>

        </div>

        <ChevronRight
          size={15}
          className="mt-1 shrink-0 text-muted-text"
        />

      </div>

    </button>
  )
}


// ----------------------------------------
// Relationship list
// ----------------------------------------

function ConnectionList({
  title,
  description,
  connections,
  icon: Icon,
  onSelectNode,
}) {

  const [expanded, setExpanded] = useState(true)

  return (
    <section>

      <button
        type="button"
        aria-expanded={expanded}
        onClick={() => setExpanded(previous => !previous)}
        className="flex w-full items-center gap-2 text-left"
      >

        <Icon
          size={16}
          className="text-lavender"
        />

        <span className="flex-1 text-xs font-semibold">
          {title}
        </span>

        <Badge variant="default">
          {connections.length}
        </Badge>

        <ChevronRight
          size={14}
          className={`text-muted-text transition-transform ${
            expanded ? 'rotate-90' : ''
          }`}
        />

      </button>

      {expanded && (

        <div className="mt-3">

          <p className="mb-3 text-[11px] leading-relaxed text-muted-text">
            {description}
          </p>

          {connections.length === 0 ? (

            <div className="rounded-lg border border-dashed border-divider p-4 text-center text-[11px] text-muted-text">
              No relationships detected.
            </div>

          ) : (

            <div className="max-h-72 space-y-2 overflow-y-auto pr-1">

              {connections.map((connection, index) => (

                <ConnectionItem
                  key={JSON.stringify([
                    connection.source,
                    connection.target,
                    connection.relationship,
                    index,
                  ])}
                  connection={connection}
                  onSelectNode={onSelectNode}
                />

              ))}

            </div>

          )}

        </div>

      )}

    </section>
  )
}


// ----------------------------------------
// Main node inspector
// ----------------------------------------

export default function NodeInspector({

  node,

  connections = {
    incoming: [],
    outgoing: [],
  },

  onSelectNode,

  onExplainNode,

  onClearSelection,

  onFocusNode,

  onAnalyzeImpact,

  neighborhoodActive = false,

  onToggleNeighborhood,

  disabled = false,

}) {

  if (!node) {

    return (
      <Card className="flex min-h-72 flex-col items-center justify-center text-center">

        <div className="rounded-2xl bg-brand/10 p-4 text-lavender">
          <Network size={30} />
        </div>

        <h2 className="mt-4 text-sm font-semibold">
          Node inspector
        </h2>

        <p className="mt-2 max-w-xs text-xs leading-relaxed text-muted-text">
          Select a file or function in the dependency graph
          to inspect its metadata and relationships.
        </p>

      </Card>
    )

  }


  const Icon = getNodeIcon(node)

  const incoming = connections.incoming || []

  const outgoing = connections.outgoing || []

  const filePath = node.file_path || node.id


  const uniqueNeighbors = new Set([
    ...incoming.map(edge => edge.source),
    ...outgoing.map(edge => edge.target),
  ])

  uniqueNeighbors.delete(node.id)


  const handleCopy = async (value, label) => {

    try {

      await navigator.clipboard.writeText(value)

      toast.success(`${label} copied.`)

    } catch {

      toast.error(`Unable to copy ${label.toLowerCase()}.`)

    }

  }


  return (
    <Card className="min-w-0 space-y-5">

      {/* Inspector header */}

      <div className="flex items-center justify-between">

        <div className="flex items-center gap-2">

          <Network
            size={16}
            className="text-lavender"
          />

          <h2 className="text-sm font-semibold">
            Node inspector
          </h2>

        </div>

        <Button
          size="icon"
          variant="ghost"
          aria-label="Clear selected node"
          onClick={onClearSelection}
        >
          <X size={16} />
        </Button>

      </div>


      {/* Selected node information */}

      <div className="rounded-xl border border-brand/20 bg-brand/5 p-4">

        <div className="flex items-start gap-3">

          <div className="rounded-xl bg-brand/10 p-3 text-lavender">
            <Icon size={23} />
          </div>

          <div className="min-w-0">

            <h3 className="break-all text-sm font-semibold">
              {getNodeName(node)}
            </h3>

            <div className="mt-2 flex flex-wrap items-center gap-2">

              <Badge variant="brand">
                {node.node_type}
              </Badge>

              {node.line != null && (
                <Badge variant="default">
                  Line {node.line}
                </Badge>
              )}

            </div>

          </div>

        </div>

        <div className="mt-4">

          <div className="mb-2 flex items-center justify-between">

            <span className="text-[10px] uppercase tracking-wider text-muted-text">
              Source file
            </span>

            <button
              type="button"
              aria-label="Copy source file path"
              onClick={() => handleCopy(filePath, 'File path')}
              className="text-muted-text hover:text-lavender"
            >
              <Copy size={13} />
            </button>

          </div>

          <p className="break-all rounded-lg border border-divider bg-void p-3 font-mono text-[11px] text-secondary-text">
            {filePath}
          </p>

        </div>

        <div className="mt-3">

          <div className="mb-2 flex items-center justify-between">

            <span className="text-[10px] uppercase tracking-wider text-muted-text">
              Node identifier
            </span>

            <button
              type="button"
              aria-label="Copy node identifier"
              onClick={() => handleCopy(node.id, 'Node ID')}
              className="text-muted-text hover:text-lavender"
            >
              <Copy size={13} />
            </button>

          </div>

          <p className="break-all font-mono text-[10px] text-secondary-text">
            {node.id}
          </p>

        </div>

      </div>


      {/* Relationship statistics */}

      <div className="grid grid-cols-2 gap-3">

        <div className="rounded-xl border border-divider bg-void p-3">

          <ArrowDownLeft
            size={17}
            className="text-success"
          />

          <p className="mt-2 text-2xl font-semibold">
            {incoming.length}
          </p>

          <p className="mt-1 text-[10px] text-muted-text">
            Incoming edges
          </p>

        </div>

        <div className="rounded-xl border border-divider bg-void p-3">

          <ArrowUpRight
            size={17}
            className="text-info"
          />

          <p className="mt-2 text-2xl font-semibold">
            {outgoing.length}
          </p>

          <p className="mt-1 text-[10px] text-muted-text">
            Outgoing edges
          </p>

        </div>

        <div className="col-span-2 flex items-center justify-between rounded-xl border border-divider bg-void p-3">

          <span className="text-xs text-secondary-text">
            Unique connected nodes
          </span>

          <span className="text-lg font-semibold">
            {uniqueNeighbors.size}
          </span>

        </div>

      </div>


      {/* Graph navigation */}

      <div className="space-y-2">

        <Button
          variant="outline"
          icon={Focus}
          className="w-full"
          disabled={disabled}
          onClick={() => onFocusNode(node.id)}
        >
          Focus selected node
        </Button>

        <Button
          variant={neighborhoodActive ? 'secondary' : 'outline'}
          icon={Network}
          className="w-full"
          disabled={disabled}
          aria-pressed={neighborhoodActive}
          onClick={onToggleNeighborhood}
        >
          {neighborhoodActive
            ? 'Show full graph'
            : 'Explore neighborhood'}
        </Button>

      </div>


      {/* Incoming relationships */}

      <ConnectionList
        title="Incoming relationships"
        description="Files or functions with detected relationships pointing to this node."
        connections={incoming}
        icon={ArrowDownLeft}
        onSelectNode={onSelectNode}
      />


      <div className="border-t border-divider" />


      {/* Outgoing relationships */}

      <ConnectionList
        title="Outgoing relationships"
        description="Nodes referenced, defined or called by this node."
        connections={outgoing}
        icon={ArrowUpRight}
        onSelectNode={onSelectNode}
      />
      {/* AI explanation */}

{/* AI explanation */}

<div className="rounded-xl border border-brand/20 bg-brand/5 p-4">

  <Sparkles
    size={21}
    className="text-lavender"
  />

  <h3 className="mt-3 text-xs font-semibold">
    Understand this node
  </h3>

  <p className="mt-2 text-[11px] leading-relaxed text-secondary-text">
    Ask AI to explain the purpose, implementation
    and relationships of this file or function.
  </p>

  <Button
    variant="outline"
    icon={Sparkles}
    className="mt-4 w-full"
    disabled={disabled || !onExplainNode}
    onClick={() => onExplainNode?.(node)}
  >
    Explain with AI
  </Button>

</div>


      {/* Change impact navigation */}

      <div className="rounded-xl border border-brand/20 bg-brand/5 p-4">

        <GitBranch
          size={21}
          className="text-lavender"
        />

        <h3 className="mt-3 text-xs font-semibold">
          Change impact analysis
        </h3>

        <p className="mt-2 text-[11px] leading-relaxed text-secondary-text">
          Investigate the potential consequences of modifying
          this file or function.
        </p>

        <Button
          icon={ArrowUpRight}
          className="mt-4 w-full"
          disabled={disabled}
          onClick={() => onAnalyzeImpact(node)}
        >
          Analyze impact
        </Button>

      </div>

      <p className="text-[10px] leading-relaxed text-muted-text">
        Relationships are derived from static analysis.
        Incoming and outgoing edges do not necessarily
        represent runtime dependencies.
      </p>

    </Card>
  )
}
