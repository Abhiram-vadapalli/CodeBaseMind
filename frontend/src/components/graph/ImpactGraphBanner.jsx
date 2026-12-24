import {
  GitBranch,
  X,
  Focus,
} from 'lucide-react'

import {
  Button,
  Badge,
} from '../ui'

import {
  IMPACT_COLORS,
  IMPACT_LABELS,
} from '../../utils/impactNavigation'


export default function ImpactGraphBanner({
  impact,
  onClear,
  onFocusTarget,
}) {

  if (!impact) return null

  const items = [
    {
      type: 'target',
      count: 1,
    },
    {
      type: 'direct',
      count: impact.directImpact.length,
    },
    {
      type: 'indirect',
      count: impact.indirectImpact.length,
    },
  ]

  return (
    <div className="space-y-4 rounded-xl border border-brand/30 bg-brand/5 p-4">

      <div className="flex flex-wrap items-start justify-between gap-3">

        <div className="flex min-w-0 items-start gap-3">

          <GitBranch
            size={21}
            className="shrink-0 text-lavender"
          />

          <div className="min-w-0">

            <div className="flex flex-wrap items-center gap-2">

              <h2 className="text-sm font-semibold">
                Impact visualization
              </h2>

              <Badge variant="brand">
                Impact mode
              </Badge>

            </div>

            <p className="mt-2 break-all font-mono text-[11px] text-secondary-text">
              {impact.targetNode}
            </p>

          </div>

        </div>

        <div className="flex flex-wrap gap-2">

          <Button
            size="sm"
            variant="outline"
            icon={Focus}
            onClick={onFocusTarget}
          >
            Focus target
          </Button>

          <Button
            size="sm"
            variant="outline"
            icon={X}
            onClick={onClear}
          >
            Exit impact mode
          </Button>

        </div>

      </div>

      <div className="flex flex-wrap gap-x-6 gap-y-3">

        {items.map(item => (

          <div
            key={item.type}
            className="flex items-center gap-2"
          >

            <span
              className="h-2.5 w-2.5 rounded-sm"
              style={{
                backgroundColor:
                  IMPACT_COLORS[item.type],
              }}
            />

            <span className="text-[11px] text-secondary-text">
              {IMPACT_LABELS[item.type]}
            </span>

            <span className="text-xs font-semibold tabular-nums">
              {item.count}
            </span>

          </div>

        ))}

      </div>

      <p className="text-[10px] leading-relaxed text-muted-text">
        Highlighted nodes represent previously detected
        potential impact. Highlighted edges represent
        relationships between these nodes, not necessarily
        individual shortest propagation paths.
        Graph filters may hide some highlighted nodes.
      </p>

    </div>
  )
}