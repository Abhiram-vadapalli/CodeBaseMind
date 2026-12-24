import { useMemo } from 'react'

import { useNavigate } from 'react-router-dom'

import {
  CircleCheck,
  AlertTriangle,
  Network,
  Sparkles,
} from 'lucide-react'

import {
  Badge,
  Alert,
  Button,
} from '../ui'

import useRepository from '../../hooks/useRepository'

import {
  calculateImpactAnalytics,
} from '../../utils/impactAnalytics'

import {
  openImpactGraph,
  buildImpactFollowUp,
} from '../../utils/impactNavigation'

import {
  openRepositoryChat,
} from '../../utils/repositoryNavigation'

import ImpactSummary from './ImpactSummary'
import AffectedComponents from './AffectedComponents'
import ImpactPaths from './ImpactPaths'
import ImpactRisk from './ImpactRisk'
import ImpactReport from './ImpactReport'


export default function ImpactResults({
  result,
  graph,
}) {

  const navigate = useNavigate()

  const {
    activeRepositoryId,
    isRepositoryReady,
  } = useRepository()

  const analytics = useMemo(
    () => calculateImpactAnalytics(result, graph),
    [result, graph]
  )

  if (!analytics) return null

  const proposedChange =
    result.proposed_change || ''


  // ----------------------------------------
  // Open impact visualization
  // ----------------------------------------

  const handleViewGraph = (
    nodeId = result.target_node
  ) => {

    if (
      !activeRepositoryId ||
      !analytics.graphConsistent
    ) {
      return
    }

    openImpactGraph(
      navigate,
      activeRepositoryId,
      result,
      nodeId
    )
  }


  // ----------------------------------------
  // Ask AI follow-up question
  // ----------------------------------------

  const handleAskAI = () => {

    if (
      !activeRepositoryId ||
      !isRepositoryReady
    ) {
      return
    }

    const question =
      buildImpactFollowUp(result)

    if (!question) return

    openRepositoryChat(
      navigate,
      activeRepositoryId,
      question
    )
  }


  return (
    <section className="min-w-0 space-y-5">

      {/* Results header */}

      <div className="flex flex-wrap items-start justify-between gap-3">

        <div className="flex items-start gap-3">

          <CircleCheck
            size={25}
            className="shrink-0 text-success"
          />

          <div>

            <h2 className="text-lg font-semibold">
              Impact analysis results
            </h2>

            <p className="mt-1 text-xs text-secondary-text">
              Detected dependency consequences and
              AI-generated recommendations for the
              selected repository component.
            </p>

          </div>

        </div>

        <Badge variant="success">
          Analysis completed
        </Badge>

      </div>


      {/* Cross-workspace actions */}

      <div className="flex flex-wrap gap-3">

        <Button
          variant="primary"
          icon={Network}
          disabled={
            !activeRepositoryId ||
            !analytics.graphConsistent
          }
          onClick={() => handleViewGraph()}
        >
          Visualize impact in graph
        </Button>

        <Button
          variant="outline"
          icon={Sparkles}
          disabled={
            !activeRepositoryId ||
            !isRepositoryReady
          }
          onClick={handleAskAI}
        >
          Ask AI about this change
        </Button>

      </div>


      <p className="text-[10px] leading-relaxed text-muted-text">
        Export the report before leaving this workspace
        if you want to retain the current analysis.
        Follow-up questions are prepared in the AI
        Workspace for your review before submission.
      </p>


      {/* Graph consistency warning */}

      {!analytics.graphConsistent && (

        <Alert
          variant="warning"
          title="Dependency graph mismatch"
        >

          <div className="flex items-start gap-2">

            <AlertTriangle
              size={17}
              className="shrink-0"
            />

            <p>
              The saved graph differs from the returned
              impact results. Component metadata,
              propagation paths and exposure metrics
              may be unavailable.
            </p>

          </div>

        </Alert>

      )}


      {/* Impact statistics */}

      <ImpactSummary
        analytics={analytics}
        proposedChange={proposedChange}
      />


      {/* Affected components and structural risk */}

      <div className="grid min-w-0 items-start gap-5 xl:grid-cols-[minmax(0,1fr)_340px]">

        <AffectedComponents
          analytics={analytics}
          onViewNode={handleViewGraph}
        />

        <ImpactRisk
          analytics={analytics}
          proposedChange={proposedChange}
        />

      </div>


      {/* AI impact report */}

      <ImpactReport
        result={result}
      />


      {/* Dependency propagation paths */}

      <ImpactPaths
        analytics={analytics}
      />

    </section>
  )
}