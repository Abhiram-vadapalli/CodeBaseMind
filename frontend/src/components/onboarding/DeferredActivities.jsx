import {
  Clock3,
  CalendarClock,
  AlertTriangle,
  CircleCheck,
} from 'lucide-react'

import {
  Card,
  Badge,
  Alert,
} from '../ui'

import {
  formatLearningMinutes,
  formatOnboardingLabel,
} from '../../utils/onboardingUtils'


export default function DeferredActivities({ path }) {

  if (!path?.budget_allocation) return null

  const allocation = path.budget_allocation

  const summary = allocation.summary || {}

  const activities = allocation.deferred_activities || []

  const activityLookup = new Map(
    (path.activities || []).map(activity => [
      activity.activity_id,
      activity.title,
    ])
  )


  return (

    <Card className="space-y-5">

      <div className="flex items-center gap-3">

        <CalendarClock size={23} className="text-lavender" />

        <div>

          <h2 className="font-semibold text-primary-text">
            Deferred Learning Activities
          </h2>

          <p className="text-sm text-muted-text">
            Activities outside your current learning budget.
          </p>

        </div>

      </div>


      {!activities.length ? (

        <div className="flex items-center gap-3 rounded-xl border border-success/20 bg-success/5 p-4">

          <CircleCheck size={20} className="text-success" />

          <p className="text-sm text-secondary-text">
            No deferred activities. The entire estimated workload
            has been allocated.
          </p>

        </div>

      ) : (

        <>

          <div className="grid grid-cols-2 gap-3 lg:grid-cols-3">

            {[
              ['Deferred activities', summary.total_deferred_activities],
              ['Deferred workload', formatLearningMinutes(summary.total_deferred_minutes)],
              ['Unused budget', formatLearningMinutes(summary.remaining_budget_minutes)],
            ].map(([label, value]) => (

              <div
                key={label}
                className="rounded-xl border border-divider p-4"
              >

                <p className="text-xl font-semibold text-warning">
                  {value ?? '—'}
                </p>

                <p className="mt-1 text-xs text-muted-text">
                  {label}
                </p>

              </div>

            ))}

          </div>


          {summary.total_deferred_critical_activities > 0 && (

            <Alert variant="warning" title="Critical activities deferred">

              {summary.total_deferred_critical_activities} critical
              activities remain outside the current schedule.

            </Alert>

          )}


          {summary.knowledge_review_allocated === false && (

            <Alert variant="warning" title="Knowledge review deferred">

              The final onboarding knowledge review could not
              be allocated within your available time.

            </Alert>

          )}


          <div className="space-y-3">

            {activities.map(activity => (

              <details
                key={activity.activity_id}
                className="rounded-xl border border-divider bg-workspace/50 p-4"
              >

                <summary className="cursor-pointer">

                  <span className="font-medium text-primary-text">
                    {activity.title}
                  </span>

                  <div className="mt-2 flex flex-wrap items-center gap-2">

                    <Badge variant="warning">Deferred</Badge>

                    <Badge>
                      {formatOnboardingLabel(activity.priority)}
                    </Badge>

                    <span className="flex items-center gap-1 text-xs text-muted-text">

                      <Clock3 size={13} />

                      {formatLearningMinutes(activity.deferred_minutes)}

                    </span>

                  </div>

                </summary>


                <div className="mt-4 space-y-3 border-t border-divider pt-4">

                  <p className="text-sm text-secondary-text">
                    {activity.description}
                  </p>

                  <div className="flex items-start gap-2 text-xs text-warning">

                    <AlertTriangle size={16} className="shrink-0" />

                    <span>{activity.allocation_reason}</span>

                  </div>

                  <div className="grid gap-3 sm:grid-cols-2">

                    <div className="rounded-lg bg-elevated p-3">

                      <p className="text-xs text-muted-text">
                        Required activity package
                      </p>

                      <p className="mt-1 font-medium text-primary-text">
                        {formatLearningMinutes(activity.required_package_minutes)}
                      </p>

                    </div>

                    <div className="rounded-lg bg-elevated p-3">

                      <p className="text-xs text-muted-text">
                        Additional time required
                      </p>

                      <p className="mt-1 font-medium text-warning">
                        {formatLearningMinutes(activity.additional_minutes_required)}
                      </p>

                    </div>

                  </div>


                  {Boolean(activity.missing_prerequisite_activity_ids?.length) && (

                    <div>

                      <h4 className="mb-2 text-xs font-semibold text-primary-text">
                        Outstanding prerequisites
                      </h4>

                      <ul className="list-disc space-y-1 pl-4 text-xs text-secondary-text">

                        {activity.missing_prerequisite_activity_ids.map(id => (

                          <li key={id}>
                            {activityLookup.get(id) || id}
                          </li>

                        ))}

                      </ul>

                    </div>

                  )}

                </div>

              </details>

            ))}

          </div>

          <p className="text-xs text-muted-text">

            Additional time estimates may overlap because activities
            can share prerequisites. Do not add these estimates together.
            Adjust your developer profile and regenerate the roadmap.

          </p>

        </>

      )}

    </Card>

  )

}