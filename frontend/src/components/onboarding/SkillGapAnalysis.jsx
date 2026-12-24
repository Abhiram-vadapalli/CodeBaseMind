import { useMemo, useState } from 'react'

import {
  BrainCircuit,
  CircleCheck,
  BookOpen,
  CircleHelp,
  AlertTriangle,
  Search,
} from 'lucide-react'

import {
  Card,
  Button,
  Badge,
  Input,
  Alert,
  EmptyState,
} from '../ui'

import {
  formatOnboardingLabel,
} from '../../utils/onboardingUtils'


const ACTIONS = {

  learn: {
    label: 'Learn',
    variant: 'warning',
    icon: BookOpen,
  },

  assess_first: {
    label: 'Assess first',
    variant: 'info',
    icon: CircleHelp,
  },

  review_repository_usage: {
    label: 'Review usage',
    variant: 'success',
    icon: CircleCheck,
  },

  clarify_declaration: {
    label: 'Clarify declaration',
    variant: 'danger',
    icon: AlertTriangle,
  },

}


export default function SkillGapAnalysis({ profile }) {

  const [search, setSearch] = useState('')

  const [action, setAction] = useState('all')

  const [showAll, setShowAll] = useState(false)


  const recommendations = useMemo(

    () => Array.isArray(profile?.learning_recommendations)
      ? profile.learning_recommendations
      : [],

    [profile]

  )


  const filtered = useMemo(() => {

    const query = search.trim().toLowerCase()

    return recommendations.filter(item => (

      (
        action === 'all' ||
        item.recommended_action === action
      )

      &&

      String(item.technology_name ?? '')
        .toLowerCase()
        .includes(query)

    ))

  }, [recommendations, search, action])


  const visible = showAll
    ? filtered
    : filtered.slice(0, 10)


  if (!profile) return null


  const summary = profile.summary || {}

  const coverage = summary.skill_coverage_percentage

  const coverageAvailable =

    typeof coverage === 'number' &&

    Number.isFinite(coverage) &&

    coverage >= 0 &&

    coverage <= 100


  const metrics = [

    {
      label: 'Matched skills',
      value: summary.total_matched_skills,
      color: 'text-success',
    },

    {
      label: 'Confirmed gaps',
      value: summary.total_confirmed_skill_gaps,
      color: 'text-warning',
    },

    {
      label: 'Unreported skills',
      value: summary.total_unreported_skills,
      color: 'text-info',
    },

    {
      label: 'Conflicting skills',
      value: summary.total_conflicting_repository_skills,
      color: 'text-danger',
    },

  ]


  return (

    <Card className="space-y-5">

      <div className="flex items-center gap-3">

        <BrainCircuit
          size={23}
          className="text-lavender"
        />

        <div>

          <h2 className="font-semibold text-primary-text">
            Personalized Skill Assessment
          </h2>

          <p className="text-sm text-muted-text">
            Compare developer declarations with repository technologies.
          </p>

        </div>

      </div>


      <div className="rounded-xl border border-brand/25 bg-brand/5 p-5">

        <div className="flex items-center justify-between gap-3">

          <div>

            <p className="text-sm text-secondary-text">
              Repository skill coverage
            </p>

            <p className="mt-1 text-xs text-muted-text">
              Based on self-reported technologies
            </p>

          </div>

          <p className="text-3xl font-semibold text-lavender">

            {coverageAvailable
              ? `${coverage.toFixed(1)}%`
              : '—'}

          </p>

        </div>


        {coverageAvailable && (

          <div
            role="progressbar"
            aria-label="Repository skill coverage"
            aria-valuemin={0}
            aria-valuemax={100}
            aria-valuenow={coverage}
            className="mt-4 h-2 overflow-hidden rounded-full bg-elevated"
          >

            <div
              className="h-full rounded-full bg-brand transition-all"
              style={{ width: `${coverage}%` }}
            />

          </div>

        )}

      </div>


      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">

        {metrics.map(metric => (

          <div
            key={metric.label}
            className="rounded-xl border border-divider p-4"
          >

            <p className={`text-2xl font-semibold ${metric.color}`}>

              {metric.value ?? '—'}

            </p>

            <p className="mt-1 text-xs text-muted-text">

              {metric.label}

            </p>

          </div>

        ))}

      </div>


      {summary.total_unreported_skills > 0 && (

        <Alert
          variant="info"
          title="Unreported technologies"
        >

          Technologies not included in your profile require assessment.
          They are not automatically considered confirmed skill gaps.

        </Alert>

      )}


      <Input
        icon={Search}
        placeholder="Search skill recommendations..."
        value={search}
        onChange={event => {

          setSearch(event.target.value)

          setShowAll(false)

        }}
      />


      <div className="flex flex-wrap gap-2">

        <Button
          size="sm"
          variant={action === 'all' ? 'secondary' : 'ghost'}
          onClick={() => {

            setAction('all')

            setShowAll(false)

          }}
        >

          All recommendations

        </Button>

        {Object.entries(ACTIONS).map(([key, item]) => (

          <Button
            key={key}
            size="sm"
            variant={action === key ? 'secondary' : 'ghost'}
            onClick={() => {

              setAction(key)

              setShowAll(false)

            }}
          >

            {item.label}

          </Button>

        ))}

      </div>


      <div className="space-y-3">

        {visible.map(item => {

          const config = ACTIONS[item.recommended_action] || {

            label: formatOnboardingLabel(item.recommended_action),

            variant: 'default',

            icon: CircleHelp,

          }

          const Icon = config.icon


          return (

            <div
              key={item.normalized_key}
              className="rounded-xl border border-divider bg-workspace/50 p-4"
            >

              <div className="flex items-start justify-between gap-3">

                <div className="flex items-center gap-3">

                  <Icon
                    size={19}
                    className="shrink-0 text-lavender"
                  />

                  <div>

                    <h3 className="font-medium text-primary-text">

                      {item.technology_name}

                    </h3>

                    <p className="mt-1 text-xs text-muted-text">

                      Recommendation {item.recommendation_order}

                    </p>

                  </div>

                </div>

                <Badge variant={config.variant}>

                  {config.label}

                </Badge>

              </div>


              <div className="mt-3 flex flex-wrap gap-2">

                {item.personalized_priority_level != null && (

                  <Badge>

                    {formatOnboardingLabel(
                      item.personalized_priority_level
                    )}

                  </Badge>

                )}

                {item.personalized_priority_score != null && (

                  <Badge variant="brand">

                    Priority score: {item.personalized_priority_score}/100

                  </Badge>

                )}

              </div>


              {typeof item.recommendation === 'string' && (

                <p className="mt-3 text-sm leading-relaxed text-secondary-text">

                  {item.recommendation}

                </p>

              )}


              {Boolean(item.reasons?.length) && (

                <details className="mt-3 border-t border-divider pt-3">

                  <summary className="cursor-pointer text-xs text-lavender">

                    Why this recommendation?

                  </summary>

                  <ul className="mt-3 list-disc space-y-2 pl-4 text-xs text-secondary-text">

                    {item.reasons.map((reason, index) => (

                      <li key={index}>

                        {typeof reason === 'string'
                          ? reason
                          : JSON.stringify(reason)}

                      </li>

                    ))}

                  </ul>

                </details>

              )}

            </div>

          )

        })}

      </div>


      {!filtered.length && (

        <EmptyState
          icon={BrainCircuit}
          title="No matching recommendations"
          description="No skill recommendations match the current filters."
        />

      )}


      {filtered.length > 10 && (

        <Button
          variant="ghost"
          onClick={() => setShowAll(value => !value)}
        >

          {showAll ? 'Show less' : 'Show all recommendations'}

        </Button>

      )}


      <p className="text-xs text-muted-text">

        Skill coverage does not measure actual developer proficiency.
        Priority scores are heuristic learning recommendations,
        not statistical confidence values.

      </p>

    </Card>

  )

}