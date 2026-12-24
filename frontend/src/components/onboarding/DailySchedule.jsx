import { useState } from 'react'

import {
  CalendarDays,
  Clock3,
  ChevronLeft,
  ChevronRight,
  BookOpen,
  Sparkles,
} from 'lucide-react'

import {
  Card,
  Button,
  Badge,
  EmptyState,
} from '../ui'

import {
  formatLearningMinutes,
  formatOnboardingLabel,
} from '../../utils/onboardingUtils'


export default function DailySchedule({
  schedule,
  onExplainFile,
}) {

  const [selectedDay, setSelectedDay] = useState(1)

  const days = schedule?.days || []

  const day = days.find(
    item => item.day_number === selectedDay
  ) || days[0]

  const summary = schedule?.summary || {}

  if (!schedule) return null


  return (

    <Card className="space-y-5">

      <div className="flex items-center gap-3">

        <CalendarDays size={23} className="text-lavender" />

        <div>

          <h2 className="font-semibold text-primary-text">
            Daily Learning Schedule
          </h2>

          <p className="text-sm text-muted-text">
            Your personalized day-by-day learning plan.
          </p>

        </div>

      </div>


      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">

        {[
          ['Learning days', summary.total_scheduled_days],
          ['Learning sessions', summary.total_learning_sessions],
          ['Multi-session activities', summary.total_multi_session_activities],
          ['Unallocated days', summary.total_unallocated_days],
        ].map(([label, value]) => (

          <div
            key={label}
            className="rounded-xl border border-divider p-4"
          >

            <p className="text-xl font-semibold text-primary-text">
              {value ?? '—'}
            </p>

            <p className="mt-1 text-xs text-muted-text">
              {label}
            </p>

          </div>

        ))}

      </div>


      {day ? (

        <>

          <div className="flex items-center justify-between gap-3">

            <Button
              variant="outline"
              size="icon"
              aria-label="Previous day"
              disabled={day.day_number <= 1}
              onClick={() => setSelectedDay(day.day_number - 1)}
            >
              <ChevronLeft size={18} />
            </Button>

            <span className="text-sm font-medium text-primary-text">
              Day {day.day_number} of {days.length}
            </span>

            <Button
              variant="outline"
              size="icon"
              aria-label="Next day"
              disabled={day.day_number >= days.length}
              onClick={() => setSelectedDay(day.day_number + 1)}
            >
              <ChevronRight size={18} />
            </Button>

          </div>


          <div className="flex gap-2 overflow-x-auto pb-2">

            {days.map(item => (

              <button
                key={item.day_number}
                type="button"
                aria-pressed={day.day_number === item.day_number}
                onClick={() => setSelectedDay(item.day_number)}
                className={`min-w-16 shrink-0 rounded-xl border p-3 text-center transition-colors ${
                  day.day_number === item.day_number
                    ? 'border-brand bg-brand/15 text-lavender'
                    : 'border-divider bg-workspace text-secondary-text hover:border-brand/40'
                }`}
              >

                <p className="text-xs">Day</p>

                <p className="mt-1 text-lg font-semibold">
                  {item.day_number}
                </p>

                <div
                  className={`mx-auto mt-2 h-1.5 w-1.5 rounded-full ${
                    item.sessions?.length
                      ? 'bg-success'
                      : 'bg-muted-text'
                  }`}
                />

              </button>

            ))}

          </div>


          <div className="rounded-xl border border-divider bg-workspace/50 p-4">

            <div className="flex flex-wrap items-center justify-between gap-2">

              <div>

                <h3 className="font-medium text-primary-text">
                  Day {day.day_number} workload
                </h3>

                <p className="mt-1 text-xs text-muted-text">
                  {formatLearningMinutes(day.scheduled_minutes)}
                  {' / '}
                  {formatLearningMinutes(day.available_minutes)}
                </p>

              </div>

              <Badge
                variant={day.sessions?.length ? 'brand' : 'default'}
              >
                {formatOnboardingLabel(day.day_status)}
              </Badge>

            </div>

            <div className="mt-4 h-2 overflow-hidden rounded-full bg-elevated">

              <div
                className="h-full rounded-full bg-brand"
                style={{
                  width: `${Math.min(
                    100,
                    Math.max(0, day.daily_utilization_percentage || 0)
                  )}%`,
                }}
              />

            </div>

            <p className="mt-2 text-xs text-muted-text">
              Unallocated time: {formatLearningMinutes(day.remaining_minutes)}
            </p>

          </div>


          <div className="space-y-3">

            {(day.sessions || []).map(session => (

              <details
                key={session.session_id}
                className="rounded-xl border border-divider p-4"
              >

                <summary className="cursor-pointer">

                  <span className="font-medium text-primary-text">
                    {session.title}
                  </span>

                  <div className="mt-2 flex flex-wrap items-center gap-2">

                    <Badge variant="brand">
                      Session {session.session_number} of{' '}
                      {session.total_activity_sessions}
                    </Badge>

                    <span className="flex items-center gap-1 text-xs text-muted-text">

                      <Clock3 size={13} />

                      {formatLearningMinutes(session.scheduled_minutes)}

                    </span>

                    {session.is_final_session && (

                      <Badge variant="info">
                        Final planned session
                      </Badge>

                    )}

                  </div>

                </summary>


                <div className="mt-4 space-y-4 border-t border-divider pt-4">

                  <p className="text-sm leading-relaxed text-secondary-text">
                    {session.description}
                  </p>

                  <p className="text-xs text-muted-text">
                    Learning window: minute {session.day_start_minute}
                    {' – '}
                    {session.day_end_minute} of the day's learning time.
                  </p>


                  <div>

                    <h4 className="mb-2 text-xs font-semibold text-primary-text">
                      Learning methods
                    </h4>

                    <div className="flex flex-wrap gap-2">

                      {Object.entries(
                        session.learning_method_minutes || {}
                      )
                        .filter(([, minutes]) => minutes > 0)
                        .map(([method, minutes]) => (

                          <Badge key={method}>
                            {formatOnboardingLabel(method)}:{' '}
                            {formatLearningMinutes(minutes)}
                          </Badge>

                        ))}

                    </div>

                  </div>


                  {Boolean(session.learning_objectives?.length) && (

                    <div>

                      <h4 className="mb-2 text-xs font-semibold text-primary-text">
                        Learning objectives
                      </h4>

                      <ul className="list-disc space-y-1 pl-4 text-sm text-secondary-text">

                        {session.learning_objectives.map((objective, i) => (

                          <li key={i}>{objective}</li>

                        ))}

                      </ul>

                    </div>

                  )}


                  {Boolean(session.source_files?.length) && (

                    <div className="space-y-2">

                      <h4 className="text-xs font-semibold text-primary-text">
                        Files to study
                      </h4>

                      {session.source_files.map(file => (

                        <div
                          key={file}
                          className="flex items-center justify-between gap-2 rounded-lg bg-workspace p-3"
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

            ))}

          </div>


          {!day.sessions?.length && (

            <EmptyState
              icon={BookOpen}
              title="No learning sessions scheduled"
              description="This day has unallocated learning time. No activity has been assigned by the current roadmap."
            />

          )}

        </>

      ) : (

        <EmptyState
          icon={CalendarDays}
          title="Schedule unavailable"
          description="Generate a personalized learning path to receive a daily schedule."
        />

      )}


      <p className="text-xs text-muted-text">

        Planned completion day: {summary.planned_completion_day ?? 'Not scheduled'}.
        Sessions represent estimated study time, not recorded completion.

      </p>

    </Card>

  )

}