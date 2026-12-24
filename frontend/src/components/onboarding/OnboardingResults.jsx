import {
  CalendarDays,
  Clock3,
  BookOpen,
  ListChecks,
  ChevronDown,
  CalendarClock,
  FileText,
  History,
} from 'lucide-react'

import {
  Card,
  Alert,
  EmptyState,
} from '../ui'

import LearningRoadmap from './LearningRoadmap'
import DailySchedule from './DailySchedule'
import DeferredActivities from './DeferredActivities'
import OnboardingReport from './OnboardingReport'
import HistoricalEvidence from './HistoricalEvidence'

import {
  formatLearningMinutes,
} from '../../utils/onboardingUtils'


function SummaryCard({
  icon: Icon,
  label,
  value,
}) {

  return (

    <Card>

      <div className="flex items-center gap-2">

        <Icon
          size={18}
          className="text-lavender"
        />

        <p className="text-xs text-muted-text">
          {label}
        </p>

      </div>

      <p className="mt-3 text-2xl font-semibold text-primary-text">

        {value ?? '—'}

      </p>

    </Card>

  )

}


function ExpandableSection({
  icon: Icon,
  title,
  description,
  children,
}) {

  return (

    <Card className="min-w-0">

      <details className="group">

        <summary className="flex cursor-pointer list-none items-center justify-between gap-3">

          <div className="flex items-start gap-3">

            <div className="rounded-lg bg-brand/10 p-2 text-lavender">

              <Icon size={20} />

            </div>

            <div>

              <p className="text-sm font-semibold">
                {title}
              </p>

              <p className="mt-1 text-xs leading-relaxed text-muted-text">
                {description}
              </p>

            </div>

          </div>

          <ChevronDown
            size={18}
            className="shrink-0 text-muted-text transition-transform group-open:rotate-180"
          />

        </summary>

        <div className="mt-5 min-w-0 border-t border-divider pt-5">

          {children}

        </div>

      </details>

    </Card>

  )

}


export default function OnboardingResults({

  learningPath,
  report,
  repositoryId,
  onExplainFile,

}) {

  const validPath =
    learningPath?.repository_id === repositoryId
      ? learningPath
      : null

  const validReport =
    report?.repository_id === repositoryId
      ? report
      : null


  if (!validPath && !validReport) return null


  const pathSchedule = validPath?.daily_schedule

  const reportSchedule = validReport?.learning_schedule


  const schedule = pathSchedule || (

    Array.isArray(reportSchedule?.days)

      ? reportSchedule

      : Array.isArray(reportSchedule)

        ? { days: reportSchedule }

        : null

  )


  const days = Array.isArray(schedule?.days)
    ? schedule.days
    : []


  const summary = schedule?.summary || {}


  const scheduledDays = days.filter(day =>

    Array.isArray(day.sessions) &&
    day.sessions.length > 0

  ).length


  const scheduledMinutes =

    summary.total_scheduled_minutes ??

    days.reduce(

      (total, day) =>

        total + (Number(day.scheduled_minutes) || 0),

      0

    )


  const totalSessions = days.reduce(

    (total, day) =>

      total + (
        Array.isArray(day.sessions)
          ? day.sessions.length
          : 0
      ),

    0

  )


  const deferredPath = validPath || (

    Array.isArray(validReport?.deferred_activities)

      ? {

          activities: [],

          budget_allocation: {

            summary:
              validReport.learning_path_summary || {},

            deferred_activities:
              validReport.deferred_activities,

          },

        }

      : null

  )


  const deferredCount =
    deferredPath?.budget_allocation
      ?.deferred_activities?.length ?? null


  return (

    <section className="min-w-0 space-y-5">


      {/* Learning plan summary */}

      <div>

        <h2 className="text-lg font-semibold">

          Your Learning Plan

        </h2>

        <p className="mt-2 text-sm text-secondary-text">

          Follow your daily schedule and understand
          the project one step at a time.

        </p>

      </div>


      {validPath?.validation?.is_valid === false && (

        <Alert
          variant="danger"
          title="Learning plan requires review"
        >

          The generated plan did not pass all
          backend validation checks.

        </Alert>

      )}


      {validPath && validReport && (

        <p className="text-xs text-muted-text">

          Your schedule uses the standalone learning plan.
          The AI report is available separately below.

        </p>

      )}


      {schedule && (

        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">

          <SummaryCard
            icon={CalendarDays}
            label="Learning days"
            value={scheduledDays}
          />

          <SummaryCard
            icon={Clock3}
            label="Total study time"
            value={formatLearningMinutes(
              scheduledMinutes
            )}
          />

          <SummaryCard
            icon={ListChecks}
            label="Learning sessions"
            value={totalSessions}
          />

        </div>

      )}


      {/* Main content — Daily schedule */}

      <div className="space-y-3">

        <div className="flex items-center gap-2">

          <CalendarDays
            size={20}
            className="text-lavender"
          />

          <h2 className="font-semibold">

            What to learn each day

          </h2>

        </div>


        {schedule && days.length > 0 ? (

          <DailySchedule
            key={
              validPath?.generated_at ||
              validReport?.generated_at ||
              'schedule'
            }
            schedule={schedule}
            onExplainFile={onExplainFile}
          />

        ) : (

          <Card>

            <EmptyState
              icon={CalendarDays}
              title="No learning schedule available"
              description="Return to your preferences and generate a learning plan."
            />

          </Card>

        )}

      </div>


      {/* Optional detailed roadmap */}

      {validPath && (

        <ExpandableSection
          icon={BookOpen}
          title="Complete learning roadmap"
          description="Explore all learning activities and their recommended order."
        >

          <LearningRoadmap
            path={validPath}
            onExplainFile={onExplainFile}
          />

        </ExpandableSection>

      )}


      {/* Optional deferred activities */}

      {deferredPath && deferredCount !== 0 && (

        <ExpandableSection
          icon={CalendarClock}
          title={
            deferredCount === null
              ? 'Topics to learn later'
              : `Topics to learn later (${deferredCount})`
          }
          description="Activities that may need additional learning time."
        >

          <DeferredActivities path={deferredPath} />

        </ExpandableSection>

      )}


      {/* Optional AI report */}

      {validReport && (

        <ExpandableSection
          icon={FileText}
          title="Detailed AI learning guide"
          description="Read personalized explanations and recommendations."
        >

          {validReport.status ===
            'onboarding_report_requires_review' && (

            <Alert
              variant="warning"
              title="Report requires review"
            >

              Some report details may require
              verification against the original code.

            </Alert>

          )}

          <OnboardingReport report={validReport} />

        </ExpandableSection>

      )}


      {/* Optional evidence */}

      {validReport && (

        <ExpandableSection
          icon={History}
          title="Sources and project history"
          description="See the repository evidence behind the AI recommendations."
        >

          <HistoricalEvidence report={validReport} />

        </ExpandableSection>

      )}

    </section>

  )

}