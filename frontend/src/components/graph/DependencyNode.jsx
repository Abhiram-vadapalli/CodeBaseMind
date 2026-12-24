import { memo } from 'react'

import {
  Handle,
  Position,
} from '@xyflow/react'

import {
  FileCode2,
  Braces,
  Notebook,
} from 'lucide-react'

import {
  IMPACT_COLORS,
  IMPACT_LABELS,
} from '../../utils/impactNavigation'


function DependencyNode({ data, selected }) {

  const isFunction =
    data.node_type === 'function'

  const isNotebook =
    !isFunction && data.id?.endsWith('.ipynb')

  const Icon = isFunction
    ? Braces
    : isNotebook
      ? Notebook
      : FileCode2

  const defaultColor = isFunction
    ? '#60a5fa'
    : isNotebook
      ? '#fb923c'
      : '#b6a1ff'

  const impactType = data.impactType

  const impactColor = IMPACT_COLORS[impactType]

  const accentColor = impactColor || defaultColor

  const subtitle = isFunction
    ? data.file_path
    : data.id

  return (
    <div
      className={`relative rounded-xl border bg-panel px-3 py-3 transition-colors ${
        selected
          ? 'border-lavender shadow-glow'
          : 'border-divider hover:border-brand/50'
      }`}
      style={{
        width: isFunction ? 220 : 250,
        borderColor: impactColor || undefined,
        backgroundColor: impactColor
          ? `${impactColor}0D`
          : undefined,
        boxShadow: impactColor
          ? `0 0 20px ${impactColor}20`
          : undefined,
        outline: selected && impactColor
          ? '2px solid #e7e8f3'
          : undefined,
        outlineOffset: 3,
      }}
    >

      <Handle
        type="target"
        position={Position.Top}
        isConnectable={false}
        style={{
          background: accentColor,
          border: '2px solid #15151f',
          width: 9,
          height: 9,
        }}
      />

      <div className="flex items-center gap-3">

        <div
          className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg"
          style={{
            backgroundColor: `${accentColor}18`,
            color: accentColor,
          }}
        >
          <Icon size={19} />
        </div>

        <div className="min-w-0 flex-1">

          <p
            className="truncate text-xs font-semibold text-primary-text"
            title={data.label}
          >
            {data.label}
          </p>

          <div className="mt-1 flex items-center gap-2">

            <span
              className="text-[10px] font-medium"
              style={{ color: accentColor }}
            >
              {isFunction
                ? 'Function'
                : isNotebook
                  ? 'Notebook'
                  : 'Source file'}
            </span>

            {isFunction && data.line != null && (
              <span className="text-[10px] text-muted-text">
                L{data.line}
              </span>
            )}

          </div>

        </div>

      </div>

      <p
        className="mt-2 truncate font-mono text-[9px] text-muted-text"
        title={subtitle}
      >
        {subtitle}
      </p>

      {/* Impact classification */}

      {impactColor && (
        <div
          className="mt-2 flex items-center gap-1.5 text-[10px] font-medium"
          style={{ color: impactColor }}
        >
          <span
            className="h-1.5 w-1.5 rounded-full"
            style={{
              backgroundColor: impactColor,
            }}
          />

          {IMPACT_LABELS[impactType]}
        </div>
      )}

      <Handle
        type="source"
        position={Position.Bottom}
        isConnectable={false}
        style={{
          background: accentColor,
          border: '2px solid #15151f',
          width: 9,
          height: 9,
        }}
      />

    </div>
  )
}

export default memo(DependencyNode)