
import { useState } from 'react'

import {
  GitBranch,
  ArrowDown,
  ChevronDown,
  ChevronRight,
} from 'lucide-react'

import {
  Card,
  Badge,
  Button,
} from '../ui'


const PATH_BATCH_SIZE = 10


function PathItem({ component }) {

  const [expanded, setExpanded] = useState(false)


  const path = component.path


  if (!path) return null


  return (

    <div className="overflow-hidden rounded-xl border border-divider bg-void">

      <button
        type="button"
        aria-expanded={expanded}
        onClick={() => setExpanded(value => !value)}
        className="flex w-full items-center gap-3 p-4 text-left hover:bg-elevated"
      >

        {expanded ? (

          <ChevronDown size={16} />

        ) : (

          <ChevronRight size={16} />

        )}


        <div className="min-w-0 flex-1">

          <p className="break-all text-xs font-medium">

            {component.name}

          </p>


          <p className="mt-1 break-all text-[10px] text-secondary-text">

            {component.id}

          </p>

        </div>


        <Badge variant={
          component.impactType === 'direct'
            ? 'info'
            : 'warning'
        }>

          {path.distance} hops

        </Badge>

      </button>


      {expanded && (

        <div className="border-t border-divider p-4">

          {path.nodeIds.map((nodeId, index) => (

            <div key={`${nodeId}-${index}`}>

              {index > 0 && (

                <div className="flex items-center gap-2 py-2 pl-4">

                  <ArrowDown
                    size={16}
                    className="text-lavender"
                  />


                  <span className="text-[10px] text-muted-text">

                    Reverse {path.relationships[index - 1]}

                  </span>

                </div>

              )}


              <div className={`rounded-lg border p-3 ${
                index === 0
                  ? 'border-brand/40 bg-brand/10'
                  : 'border-divider bg-panel'
              }`}>

                <p className="text-[10px] uppercase tracking-wide text-muted-text">

                  {index === 0

                    ? 'Selected target'

                    : `Dependent node · Level ${index}`}

                </p>


                <p className="mt-2 break-all font-mono text-[11px]">

                  {nodeId}

                </p>

              </div>

            </div>

          ))}

        </div>

      )}

    </div>

  )

}


export default function ImpactPaths({

  analytics,

}) {

  const [visibleCount, setVisibleCount] =
    useState(PATH_BATCH_SIZE)


  const components = [...analytics.validPaths].sort(

    (a, b) => a.path.distance - b.path.distance

  )


  return (

    <Card>

      <div className="flex items-center gap-3">

        <GitBranch
          size={21}
          className="text-lavender"
        />


        <div>

          <h2 className="text-sm font-semibold">

            Dependency propagation paths

          </h2>


          <p className="mt-1 text-xs text-secondary-text">

            Shortest detected paths from the target to dependent nodes.

          </p>

        </div>

      </div>


      <div className="mt-5 space-y-3">

        {!analytics.graphConsistent ? (

          <p className="text-xs text-warning">

            The current graph does not match the impact
            response. Paths are unavailable until the
            analysis is refreshed.

          </p>

        ) : components.length === 0 ? (

          <p className="py-6 text-center text-xs text-secondary-text">

            No dependency propagation paths detected.

          </p>

        ) : (

          components

            .slice(0, visibleCount)

            .map(component => (

              <PathItem
                key={component.id}
                component={component}
              />

            ))

        )}

      </div>


      {analytics.graphConsistent &&
        components.length > visibleCount && (

        <Button
          variant="outline"
          className="mt-4 w-full"
          onClick={() => setVisibleCount(
            previous => previous + PATH_BATCH_SIZE
          )}
        >

          Show more paths

        </Button>

      )}


      <p className="mt-4 text-[10px] leading-relaxed text-muted-text">

        Paths are reconstructed from the saved dependency
        graph using reverse traversal of imports and calls.
        Only one shortest path per affected node is shown.

      </p>

    </Card>

  )

}
