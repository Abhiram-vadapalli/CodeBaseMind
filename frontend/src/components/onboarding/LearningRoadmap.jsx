import {
  Route,
  Clock3,
  CalendarDays,
  BookOpen,
  CircleCheck,
  Sparkles,
} from 'lucide-react'

import {
  Card,
  Badge,
  Button,
  Alert,
  EmptyState,
} from '../ui'

import {
  formatLearningMinutes,
  formatOnboardingLabel,
} from '../../utils/onboardingUtils'


const PRIORITY_VARIANTS = {
  critical: 'danger',
  high: 'warning',
  medium: 'info',
  low: 'default',
}


export default function LearningRoadmap({
  path,
  onExplainFile,
}) {

  if (!path) return null

  const allocation = path.budget_allocation || {}

  const summary = allocation.summary || {}

  const validation = path.learning_path_validation || {}

  const schedule = path.daily_schedule?.summary || {}

  const activities = allocation.allocated_activities || []

  const activityLookup = new Map(
    (path.activities || []).map(activity => [
      activity.activity_id,
      activity.title,
    ])
  )

  const coverage = summary.workload_coverage_percentage

  const coverageAvailable =
    typeof coverage === 'number' &&
    Number.isFinite(coverage) &&
    coverage >= 0 &&
    coverage <= 100

  const metrics = [
    {
      label: 'Available time',
      value: formatLearningMinutes(
        summary.total_available_minutes
      ),
      icon: Clock3,
    },
    {
      label: 'Estimated workload',
      value: formatLearningMinutes(
        summary.total_workload_minutes
      ),
      icon: BookOpen,
    },
    {
      label: 'Scheduled activities',
      value: summary.total_allocated_activities,
      icon: Route,
    },
    {
      label: 'Scheduled days',
      value: schedule.total_scheduled_days,
      icon: CalendarDays,
    },
  ]


  return (

    <Card className="space-y-6">

      <div className="flex flex-wrap items-start justify-between gap-3">

        <div className="flex items-center gap-3">

          <Route size={24} className="text-lavender" />

          <div>

            <h2 className="font-semibold text-primary-text">
              Personalized Learning Roadmap
            </h2>

            <p className="mt-1 text-sm text-muted-text">
              Dependency-aware learning activities tailored to your profile.
            </p>

          </div>

        </div>

        <Badge
          variant={
            validation.is_valid === false
              ? 'danger'
              : validation.is_valid === true
                ? 'success'
                : 'default'
          }
        >
          {formatOnboardingLabel(
            validation.readiness || path.status || 'Unknown'
          )}
        </Badge>

      </div>


      {validation.is_valid === false && (

        <Alert variant="danger" title="Invalid learning path">

          This roadmap failed backend validation.
          Regenerate it before relying on its schedule.

        </Alert>

      )}


      <div className="grid grid-cols-2 gap-3 xl:grid-cols-4">

        {metrics.map(metric => (

          <div
            key={metric.label}
            className="rounded-xl border border-divider bg-workspace/50 p-4"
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


      <div className="rounded-xl border border-brand/25 bg-brand/5 p-5">

        <div className="flex items-center justify-between gap-3">

          <div>

            <p className="text-sm text-secondary-text">
              Planned workload coverage
            </p>

            <p className="mt-1 text-xs text-muted-text">
              Allocated learning time ÷ estimated workload
            </p>

          </div>

          <p className="text-2xl font-semibold text-lavender">
            {coverageAvailable ? `${coverage.toFixed(1)}%` : '—'}
          </p>

        </div>

        {coverageAvailable && (

          <div
            role="progressbar"
            aria-label="Planned workload coverage"
            aria-valuemin={0}
            aria-valuemax={100}
            aria-valuenow={coverage}
            className="mt-4 h-2 overflow-hidden rounded-full bg-elevated"
          >

            <div
              className="h-full rounded-full bg-brand"
              style={{ width: `${coverage}%` }}
            />

          </div>

        )}

        <div className="mt-4 grid grid-cols-2 gap-3 text-xs">

          <div>

            <p className="text-muted-text">Allocated time</p>

            <p className="mt-1 text-success">
              {formatLearningMinutes(
                summary.total_allocated_minutes
              )}
            </p>

          </div>

          <div>

            <p className="text-muted-text">Deferred workload</p>

            <p className="mt-1 text-warning">
              {formatLearningMinutes(
                summary.total_deferred_minutes
              )}
            </p>

          </div>

        </div>

      </div>


      {summary.total_deferred_activities > 0 && (

        <Alert variant="warning" title="Partial learning roadmap">

          {summary.total_deferred_activities} activities could not
          fit within the current learning budget.

          Increase the available learning time and regenerate
          the roadmap if you want broader coverage.

        </Alert>

      )}


      <div className="space-y-4">

        {activities.map((activity, index) => (

          <div
            key={activity.activity_id}
            className="flex items-start gap-3"
          >

            <div className="flex w-9 shrink-0 flex-col items-center">

              <div className="flex h-9 w-9 items-center justify-center rounded-full border border-brand/30 bg-brand/10 text-sm font-semibold text-lavender">

                {activity.allocation_position ?? index + 1}

              </div>

              {index < activities.length - 1 && (

                <div className="mt-2 h-10 w-px bg-divider" />

              )}

            </div>


            <details className="min-w-0 flex-1 rounded-xl border border-divider bg-workspace/50 p-4">

              <summary className="cursor-pointer">

                <span className="font-medium text-primary-text">
                  {activity.title}
                </span>

                <div className="mt-2 flex flex-wrap items-center gap-2">

                  <Badge
                    variant={
                      PRIORITY_VARIANTS[activity.priority] || 'default'
                    }
                  >
                    {formatOnboardingLabel(activity.priority)}
                  </Badge>

                  <Badge>
                    {formatOnboardingLabel(activity.activity_type)}
                  </Badge>

                  <span className="text-xs text-muted-text">
                    {formatLearningMinutes(activity.estimated_minutes)}
                  </span>

                </div>

              </summary>


              <div className="mt-4 space-y-4 border-t border-divider pt-4">

                <p className="text-sm leading-relaxed text-secondary-text">
                  {activity.description}
                </p>

                <p className="text-xs text-muted-text">
                  {activity.allocation_reason}
                </p>


                {Boolean(activity.learning_objectives?.length) && (

                  <div>

                    <h4 className="mb-2 text-xs font-semibold text-primary-text">
                      Learning objectives
                    </h4>

                    <ul className="list-disc space-y-1 pl-4 text-sm text-secondary-text">

                      {activity.learning_objectives.map((objective, i) => (

                        <li key={i}>{objective}</li>

                      ))}

                    </ul>

                  </div>

                )}


                {Boolean(activity.prerequisite_activity_ids?.length) && (

                  <div>

                    <h4 className="mb-2 text-xs font-semibold text-primary-text">
                      Prerequisite activities
                    </h4>

                    <div className="flex flex-wrap gap-2">

                      {activity.prerequisite_activity_ids.map(id => (

                        <Badge key={id}>
                          {activityLookup.get(id) || id}
                        </Badge>

                      ))}

                    </div>

                  </div>

                )}


                {Boolean(activity.technologies?.length) && (

                  <div className="flex flex-wrap gap-2">

                    {activity.technologies.map(technology => (

                      <Badge key={technology} variant="brand">
                        {technology}
                      </Badge>

                    ))}

                  </div>

                )}


                {Boolean(activity.source_files?.length) && (

                  <div className="space-y-2">

                    <h4 className="text-xs font-semibold text-primary-text">
                      Repository files
                    </h4>

                    {activity.source_files.map(file => (

                      <div
                        key={file}
                        className="flex items-center justify-between gap-2 rounded-lg border border-divider p-2"
                      >

                        <span className="min-w-0 break-all font-mono text-xs text-secondary-text">
                          {file}
                        </span>

                        {onExplainFile && (

                          <Button
                            variant="ghost"
                            size="icon"
                            aria-label={`Explain ${file}`}
                            onClick={() => onExplainFile(file)}
                          >
                            <Sparkles size={15} />
                          </Button>

                        )}

                      </div>

                    ))}

                  </div>

                )}

              </div>

            </details>

          </div>

        ))}

      </div>


      {!activities.length && (

        <EmptyState
          icon={Route}
          title="No activities allocated"
          description="Increase your available learning time to accommodate complete activity packages."
        />

      )}


      {validation.is_valid === true && (

        <div className="flex items-center gap-2 rounded-xl border border-divider p-3 text-xs text-success">

          <CircleCheck size={17} />

          Backend validation: {validation.passed_checks ?? '—'} of{' '}
          {validation.total_checks ?? '—'} checks passed.

        </div>

      )}


      <p className="text-xs text-muted-text">

        Roadmap coverage measures planned learning time,
        not completed learning or developer proficiency.

      </p>

    </Card>

  )

}