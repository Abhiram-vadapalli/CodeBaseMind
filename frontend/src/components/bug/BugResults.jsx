import { useMemo } from 'react'

import { useNavigate } from 'react-router-dom'

import {
  CircleCheck,
  Sparkles,
  Network,
} from 'lucide-react'

import {
  Badge,
  Alert,
  Button,
} from '../ui'

import useRepository from '../../hooks/useRepository'

import {
  calculateBugAnalytics,
} from '../../utils/bugAnalytics'

import BugSummary from './BugSummary'

import SuspiciousComponents from './SuspiciousComponents'

import BugSourceEvidence from './BugSourceEvidence'

import BugReport from './BugReport'

import {
  openRepositoryChat,
  openBugDependencyGraph,
} from '../../utils/repositoryNavigation'


export default function BugResults({
  result,
  errorText = '',
  durationMs,
}) {

  const navigate = useNavigate()

  const {
    activeRepositoryId,
    isRepositoryReady,
  } = useRepository()

  const analytics = useMemo(
    () => calculateBugAnalytics(result),
    [result]
  )

  if (!analytics) return null

  if (result.repository_id !== activeRepositoryId) {

    return (

      <Alert
        variant="warning"
        title="Repository mismatch"
      >
        These investigation results belong to
        another repository.
      </Alert>

    )

  }


  const handleAskAI = () => {

    if (!isRepositoryReady) return

    const question = [

      'Investigate this repository error:',

      errorText.slice(0, 1400),

      'Explain possible root causes, supporting evidence,',

      'recommended fixes and verification steps.',

      'Do not assume the cause is confirmed.',

    ].join('\n').slice(0, 2000)

    openRepositoryChat(
      navigate,
      activeRepositoryId,
      question
    )

  }


  const handleExplainFile = filePath => {

    if (!isRepositoryReady) return

    const question = [

      `Investigate the file "${filePath.slice(0, 500)}"`,

      'in relation to the following error:',

      errorText.slice(0, 1000),

      'Explain relevant code and potential causes.',

      'Support conclusions with repository evidence.',

    ].join('\n').slice(0, 2000)

    openRepositoryChat(
      navigate,
      activeRepositoryId,
      question
    )

  }
  const handleViewFile = filePath => {

  openBugDependencyGraph(
    navigate,
    activeRepositoryId,
    filePath
  )

}


  return (

    <section className="min-w-0 space-y-5">

      <div className="flex flex-wrap items-start justify-between gap-3">

        <div className="flex items-start gap-3">

          <CircleCheck
            size={25}
            className="shrink-0 text-success"
          />

          <div>

            <h2 className="text-lg font-semibold">
              Bug investigation results
            </h2>

            <p className="mt-1 text-xs text-secondary-text">
              Repository evidence and AI debugging recommendations.
            </p>

          </div>

        </div>

        <Badge variant="success">
          Investigation completed
        </Badge>

      </div>


      <div className="flex flex-wrap gap-3">

        <Button
          icon={Sparkles}
          disabled={!isRepositoryReady}
          onClick={handleAskAI}
        >
          Continue investigation with AI
        </Button>

        <Button
          variant="outline"
          icon={Network}
          onClick={() =>
            navigate('/dependencies')
          }
        >
          Explore dependency graph
        </Button>

      </div>


      <p className="text-[10px] text-muted-text">
        Export the report before leaving this page
        to retain your investigation results.
      </p>


      {analytics.graphAvailable !== true && (

        <Alert
          variant="warning"
          title="Dependency context limited"
        >

          {analytics.graphAvailable === false
            ? 'No dependency graph was available during this investigation.'
            : 'Dependency graph availability could not be determined.'}

          {' '}Some related components may not
          have been identified.

        </Alert>

      )}


      {analytics.sources.length === 0 && (

        <Alert
          variant="warning"
          title="Limited source evidence"
        >

          No source references were returned.
          Treat AI-generated conclusions as
          unverified hypotheses.

        </Alert>

      )}


      <BugSummary
        analytics={analytics}
        durationMs={durationMs}
      />


      <div className="grid min-w-0 items-start gap-5 xl:grid-cols-2">

        <SuspiciousComponents

  analytics={analytics}

  onExplainFile={
    isRepositoryReady
      ? handleExplainFile
      : undefined
  }

  onViewFile={handleViewFile}

/>

        <BugSourceEvidence
          analytics={analytics}
        />

      </div>


      <BugReport
        result={result}
        errorText={errorText}
      />

    </section>

  )

}