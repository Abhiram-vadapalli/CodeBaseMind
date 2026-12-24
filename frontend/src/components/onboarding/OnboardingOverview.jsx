import {
  Layers3,
  FileCode2,
  Network,
  BookOpen,
  ScanSearch,
  RefreshCw,
  CircleCheck,
  Clock3,
} from 'lucide-react'

import {
  Card,
  Badge,
  Button,
  Alert,
} from '../ui'

import {
  formatOnboardingLabel,
  formatLearningMinutes,
} from '../../utils/onboardingUtils'


export default function OnboardingOverview({

  technologyProfile,

  architectureProfile,

  importantFileProfile,

  learningOrder,

  busy = false,

  onGenerate,

  onReload,

}) {

  const technology = technologyProfile?.summary || {}

  const architecture = architectureProfile?.summary || {}

  const files = importantFileProfile?.summary || {}


  const profiles = [

    {
      label: 'Technology detection',
      profile: technologyProfile,
    },

    {
      label: 'Architecture analysis',
      profile: architectureProfile,
    },

    {
      label: 'Important file identification',
      profile: importantFileProfile,
    },

    {
      label: 'Dependency learning order',
      profile: learningOrder,
    },

  ]


  const availableCount = profiles.filter(
    item => Boolean(item.profile)
  ).length


  const metrics = [

    {
      label: 'Technologies',
      value: technology.total_unique_technologies,
      icon: Layers3,
    },

    {
      label: 'Application layers',
      value: architecture.total_application_layers,
      icon: Network,
    },

    {
      label: 'Essential files',
      value: files.total_essential_files,
      icon: FileCode2,
    },

    {
      label: 'Core reading time',
      value: formatLearningMinutes(
        files.estimated_core_review_minutes
      ),
      icon: BookOpen,
    },

  ]


  return (

    <Card className="space-y-5">

      <div className="flex flex-wrap items-start justify-between gap-3">

        <div>

          <h2 className="font-semibold text-primary-text">
            Repository Assessment
          </h2>

          <p className="mt-1 text-sm text-muted-text">
            Understand the repository before building a learning plan.
          </p>

        </div>

        <Badge
          variant={
            availableCount === 4
              ? 'success'
              : 'default'
          }
        >

          {availableCount}/4 profiles available

        </Badge>

      </div>


      <div className="grid grid-cols-2 gap-3 xl:grid-cols-4">

        {metrics.map(metric => (

          <div
            key={metric.label}
            className="rounded-xl border border-divider bg-workspace/60 p-4"
          >

            <metric.icon
              size={19}
              className="mb-3 text-lavender"
            />

            <p className="text-xl font-semibold text-primary-text">

              {metric.value ?? '—'}

            </p>

            <p className="mt-1 text-xs text-muted-text">

              {metric.label}

            </p>

          </div>

        ))}

      </div>


      <div className="space-y-2">

        {profiles.map(item => (

          <div
            key={item.label}
            className="flex items-center justify-between gap-3 rounded-lg border border-divider p-3"
          >

            <div className="flex items-center gap-3">

              {item.profile ? (

                <CircleCheck
                  size={17}
                  className="text-success"
                />

              ) : (

                <Clock3
                  size={17}
                  className="text-muted-text"
                />

              )}

              <span className="text-sm text-secondary-text">

                {item.label}

              </span>

            </div>

            <Badge
              variant={
                item.profile?.status === 'partial'
                  ? 'warning'
                  : 'default'
              }
            >

              {item.profile
                ? formatOnboardingLabel(
                    item.profile.status || 'Available'
                  )
                : 'Not generated'}

            </Badge>

          </div>

        ))}

      </div>


      {architecture.dependency_graph_available === false && (

        <Alert
          variant="warning"
          title="Dependency graph unavailable"
        >

          Architecture and reading recommendations may be partial.
          Generate the dependency graph in the Dependencies workspace
          before refreshing the assessment.

        </Alert>

      )}


      <div className="flex flex-wrap gap-3">

        <Button
          disabled={busy}
          onClick={onGenerate}
        >

          <ScanSearch size={17} />

          {availableCount === 4
            ? 'Regenerate assessment'
            : 'Analyze repository'}

        </Button>

        <Button
          variant="outline"
          disabled={busy}
          onClick={onReload}
        >

          <RefreshCw size={16} />

          Reload saved profiles

        </Button>

      </div>

    </Card>

  )

}