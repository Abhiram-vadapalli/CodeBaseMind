
import {
  GitBranch,
  Sparkles,
  Info,
  Square,
  RotateCcw,
} from 'lucide-react'

import {
  Card,
  Button,
  Textarea,
  Badge,
} from '../ui'

import ImpactTargetSelector from './ImpactTargetSelector'


const MAX_CHANGE_LENGTH = 5000


const CHANGE_EXAMPLES = [

  'Refactor the existing implementation to improve performance.',

  'Change the function parameters and return value.',

  'Remove this component and replace it with a new implementation.',

  'Modify the database interaction and error-handling logic.',

]


export default function ImpactForm({

  nodes = [],

  targetNode = '',

  proposedChange = '',

  onTargetChange,

  onProposedChange,

  onSubmit,

  onCancel,

  onReset,

  isAnalyzing = false,

  disabled = false,

}) {

  const validTarget = nodes.some(

    node => node.id === targetNode

  )


  const canSubmit =

    validTarget &&

    targetNode.length <= 2000 &&

    proposedChange.length <= MAX_CHANGE_LENGTH &&

    !disabled &&

    !isAnalyzing


  const handleSubmit = event => {

    event.preventDefault()

    if (!canSubmit) return

    onSubmit(
      targetNode,
      proposedChange.trim()
    )

  }


  return (

    <Card>

      <form
        onSubmit={handleSubmit}
        className="space-y-6"
      >

        {/* Form header */}

        <div className="flex items-start gap-3">

          <div className="rounded-xl border border-brand/20 bg-brand/10 p-3 text-lavender">

            <GitBranch size={22} />

          </div>


          <div>

            <h2 className="text-sm font-semibold">

              Configure proposed change

            </h2>


            <p className="mt-1 text-xs leading-relaxed text-secondary-text">

              Choose a repository component and describe
              the modification you are considering.

            </p>

          </div>

        </div>


        {/* Target selector */}

        <ImpactTargetSelector
          nodes={nodes}
          value={targetNode}
          onChange={onTargetChange}
          disabled={disabled || isAnalyzing}
        />


        <div className="border-t border-divider" />


        {/* Proposed change */}

        <div className="space-y-3">

          <div className="flex items-center justify-between gap-2">

            <label
              htmlFor="proposed-change"
              className="text-xs font-medium"
            >

              Proposed change

            </label>


            <Badge variant="default">

              Optional

            </Badge>

          </div>


          <Textarea
            id="proposed-change"
            value={proposedChange}
            rows={6}
            maxLength={MAX_CHANGE_LENGTH}
            disabled={disabled || isAnalyzing}
            placeholder="Describe what you plan to change, such as modifying function parameters, replacing an algorithm, removing a dependency or changing database logic..."
            onChange={event =>
              onProposedChange(event.target.value)
            }
          />


          <div className="flex justify-between gap-3">

            <span className="text-[10px] text-muted-text">

              More specific changes provide better context.

            </span>


            <span className="shrink-0 text-[10px] tabular-nums text-muted-text">

              {proposedChange.length} / {MAX_CHANGE_LENGTH}

            </span>

          </div>

        </div>


        {/* Example changes */}

        <div>

          <p className="mb-3 text-[11px] font-medium text-secondary-text">

            Example changes

          </p>


          <div className="grid gap-2 sm:grid-cols-2">

            {CHANGE_EXAMPLES.map(example => (

              <button
                key={example}
                type="button"
                disabled={disabled || isAnalyzing}
                onClick={() => onProposedChange(example)}
                className="rounded-lg border border-divider bg-void p-3 text-left text-[11px] leading-relaxed text-secondary-text transition-colors hover:border-brand/40 hover:bg-brand/5 hover:text-lavender disabled:opacity-50"
              >

                {example}

              </button>

            ))}

          </div>

        </div>


        {/* Analysis scope */}

        <div className="flex items-start gap-3 rounded-xl border border-brand/20 bg-brand/5 p-3">

          <Info
            size={17}
            className="shrink-0 text-lavender"
          />


          <p className="text-[11px] leading-relaxed text-secondary-text">

            This analysis uses detected repository
            dependencies and AI reasoning. It does not
            modify or execute your source code.

          </p>

        </div>


        {/* Form actions */}

        <div className="flex flex-wrap gap-3">

          {isAnalyzing ? (

            <Button
              variant="danger"
              icon={Square}
              className="flex-1"
              onClick={onCancel}
            >

              Cancel analysis

            </Button>

          ) : (

            <Button
              type="submit"
              icon={Sparkles}
              disabled={!canSubmit}
              className="flex-1"
            >

              Run Impact Analysis

            </Button>

          )}


          <Button
            variant="outline"
            icon={RotateCcw}
            disabled={isAnalyzing}
            onClick={onReset}
          >

            Reset

          </Button>

        </div>

      </form>

    </Card>

  )

}
