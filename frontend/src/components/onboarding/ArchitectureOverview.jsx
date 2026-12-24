import {
  Network,
  Layers3,
  FileCode2,
  FolderTree,
  ArrowRight,
  Sparkles,
} from 'lucide-react'

import {
  Card,
  Button,
  Badge,
  Alert,
} from '../ui'

import {
  formatOnboardingLabel,
} from '../../utils/onboardingUtils'


export default function ArchitectureOverview({

  profile,

  onExploreGraph,

  onExplainFile,

}) {

  if (!profile) return null

  const summary = profile.summary || {}


  const metrics = [

    {
      label: 'Application layers',
      value: summary.total_application_layers,
    },

    {
      label: 'Architecture patterns',
      value: summary.total_architecture_patterns,
    },

    {
      label: 'Modules',
      value: summary.total_modules,
    },

    {
      label: 'Module relationships',
      value: summary.total_module_relationships,
    },

    {
      label: 'Directories',
      value: summary.total_directories,
    },

    {
      label: 'Circular dependency groups',
      value: summary.total_circular_dependency_groups,
    },

  ]


  const readingPoints = [

    {
      label: 'Primary entry point',
      path: summary.primary_entry_point,
      type: summary.primary_entry_point_type,
    },

    {
      label: 'Recommended reading point',
      path: summary.recommended_reading_point,
    },

  ]


  return (

    <Card className="space-y-5">

      <div className="flex items-center justify-between gap-3">

        <div className="flex items-center gap-3">

          <Network
            size={22}
            className="text-lavender"
          />

          <div>

            <h2 className="font-semibold text-primary-text">
              Repository Architecture
            </h2>

            <p className="text-sm text-muted-text">
              Structure, entry points and component relationships.
            </p>

          </div>

        </div>

        <Badge
          variant={
            profile.status === 'partial'
              ? 'warning'
              : 'default'
          }
        >

          {formatOnboardingLabel(profile.status)}

        </Badge>

      </div>


      <div className="rounded-xl border border-brand/25 bg-brand/5 p-5">

        <div className="flex items-center gap-3">

          <Layers3
            size={25}
            className="text-lavender"
          />

          <div>

            <p className="text-xs text-muted-text">
              Primary detected architecture
            </p>

            <h3 className="mt-1 text-lg font-semibold text-primary-text">

              {typeof summary.primary_architecture === 'string'
                ? formatOnboardingLabel(summary.primary_architecture)
                : 'Not available'}

            </h3>

          </div>

        </div>

      </div>


      <div className="grid grid-cols-2 gap-3 lg:grid-cols-3">

        {metrics.map(metric => (

          <div
            key={metric.label}
            className="rounded-xl border border-divider p-4"
          >

            <p className="text-xl font-semibold text-primary-text">

              {metric.value ?? '—'}

            </p>

            <p className="mt-1 text-xs text-muted-text">

              {metric.label}

            </p>

          </div>

        ))}

      </div>


      <div className="space-y-3">

        {readingPoints.map(point => (

          <div
            key={point.label}
            className="rounded-xl border border-divider p-4"
          >

            <div className="flex items-start gap-3">

              <FileCode2
                size={19}
                className="shrink-0 text-lavender"
              />

              <div className="min-w-0 flex-1">

                <p className="text-xs text-muted-text">

                  {point.label}

                </p>

                <p className="mt-1 break-all text-sm text-primary-text">

                  {point.path || 'Not detected'}

                </p>

                {point.type && (

                  <p className="mt-1 text-xs text-secondary-text">

                    {formatOnboardingLabel(point.type)}

                  </p>

                )}

              </div>

              {point.path && onExplainFile && (

                <Button
                  variant="ghost"
                  size="icon"
                  title="Explain this file with AI"
                  aria-label="Explain this file with AI"
                  onClick={() => onExplainFile(point.path)}
                >

                  <Sparkles size={17} />

                </Button>

              )}

            </div>

          </div>

        ))}

      </div>


      {summary.dependency_graph_available === false && (

        <Alert
          variant="warning"
          title="Limited architecture evidence"
        >

          Dependency-based architecture information is unavailable.
          Generate the dependency graph and refresh this assessment.

        </Alert>

      )}


      <div className="flex items-center justify-between gap-3 rounded-xl border border-divider p-4">

        <div className="flex items-center gap-3">

          <FolderTree
            size={20}
            className="text-lavender"
          />

          <div>

            <p className="text-sm text-primary-text">
              Dependency Explorer
            </p>

            <p className="text-xs text-muted-text">
              Explore repository relationships visually.
            </p>

          </div>

        </div>

        <Button
          variant="outline"
          size="sm"
          onClick={onExploreGraph}
        >

          Explore

          <ArrowRight size={15} />

        </Button>

      </div>


      <p className="text-xs text-muted-text">

        Architecture is inferred from static evidence.
        Runtime behavior and deployment topology are not verified.

      </p>

    </Card>

  )

}