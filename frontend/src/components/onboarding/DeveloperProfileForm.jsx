import { useState } from 'react'

import {
  Clock3,
  RotateCcw,
  GraduationCap,
  ScanSearch,
  ChevronDown,
  ArrowRight,
} from 'lucide-react'

import {
  Card,
  Button,
  Input,
  Textarea,
  Select,
} from '../ui'

import {
  EXPERIENCE_LEVELS,
  DEVELOPER_ROLES,
  LEARNING_PREFERENCES,
  calculateLearningHours,
} from '../../utils/onboardingUtils'


function toText(value, separator = ', ') {
  return Array.isArray(value)
    ? value.join(separator)
    : value ?? ''
}


export default function DeveloperProfileForm({

  profile,
  errors = {},
  onChange,
  onReset,
  onAnalyzeSkills,
  onGeneratePath,
  onGenerateReport,
  busy = false,
  disabled = false,

}) {

  const [refreshProfiles, setRefreshProfiles] =
    useState(false)

  const locked = busy || disabled

  const learningHours = calculateLearningHours(profile)

  const options = { refreshProfiles }

  const advancedFields = [
    'developer_name',
    'years_of_experience',
    'unfamiliar_technologies',
    'learning_objectives',
    'learning_preference',
    'assigned_task',
  ]

  const hasAdvancedErrors = advancedFields.some(
    field => Boolean(errors[field])
  )


  function renderError(field) {

    return errors[field] ? (

      <p className="mt-1 text-xs text-danger">
        {errors[field]}
      </p>

    ) : null

  }


  return (

    <Card className="space-y-6 p-5 sm:p-8">

      {/* Header */}

      <div className="flex items-start justify-between gap-3">

        <div>

          <h2 className="text-lg font-semibold">
            Tell us about yourself
          </h2>

          <p className="mt-2 text-sm text-secondary-text">
            Answer a few questions to create your
            personalized learning plan.
          </p>

        </div>

        <Button
          variant="ghost"
          size="sm"
          disabled={locked}
          onClick={() => {
            setRefreshProfiles(false)
            onReset()
          }}
        >

          <RotateCcw size={15} />

          Reset

        </Button>

      </div>


      {/* Question 1 */}

      <div className="space-y-2">

        <p className="text-sm font-medium">
          1. What is your experience level?
        </p>

        <div className="grid gap-3 sm:grid-cols-3">

          {[
            {
              value: 'beginner',
              title: 'Beginner',
              description: "I'm new to this.",
            },
            {
              value: 'intermediate',
              title: 'Intermediate',
              description: 'I know the basics.',
            },
            {
              value: 'advanced',
              title: 'Advanced',
              description: 'I have experience.',
            },
          ].map(level => (

            <button
              key={level.value}
              type="button"
              disabled={locked}
              aria-pressed={
                profile.experience_level === level.value
              }
              onClick={() =>
                onChange(
                  'experience_level',
                  level.value
                )
              }
              className={`rounded-xl border p-4 text-left transition-colors ${
                profile.experience_level === level.value
                  ? 'border-brand bg-brand/10'
                  : 'border-divider bg-elevated/30 hover:border-brand/40'
              }`}
            >

              <p className="text-sm font-semibold">
                {level.title}
              </p>

              <p className="mt-2 text-xs text-muted-text">
                {level.description}
              </p>

            </button>

          ))}

        </div>

        {renderError('experience_level')}

      </div>


      {/* Question 2 */}

      <div>

        <Select
          label="2. What is your role?"
          options={DEVELOPER_ROLES}
          value={profile.target_role}
          disabled={locked}
          onChange={event =>
            onChange(
              'target_role',
              event.target.value
            )
          }
        />

        {renderError('target_role')}

      </div>


      {/* Question 3 */}

      <div>

        <Textarea
          label="3. What technologies do you already know?"
          placeholder="For example: Python, SQL, React"
          rows={3}
          value={toText(profile.known_technologies)}
          disabled={locked}
          onChange={event =>
            onChange(
              'known_technologies',
              event.target.value
            )
          }
        />

        <p className="mt-2 text-xs text-muted-text">
          Separate technologies using commas.
          Leave this empty if you are just starting.
        </p>

        {renderError('known_technologies')}

      </div>


      {/* Questions 4 and 5 */}

      <div className="grid gap-4 sm:grid-cols-2">

        <Input
          label="4. How many days can you spend?"
          type="number"
          min={1}
          max={90}
          step={1}
          value={profile.available_days}
          error={errors.available_days}
          disabled={locked}
          onChange={event =>
            onChange(
              'available_days',
              event.target.value
            )
          }
        />

        <Input
          label="5. How many hours per day?"
          type="number"
          min={0.5}
          max={12}
          step={0.5}
          value={profile.hours_per_day}
          error={errors.hours_per_day}
          disabled={locked}
          onChange={event =>
            onChange(
              'hours_per_day',
              event.target.value
            )
          }
        />

      </div>


      {/* Total learning time */}

      <div className="flex items-center justify-between rounded-xl border border-divider bg-elevated/40 p-4">

        <div className="flex items-center gap-3">

          <Clock3
            size={23}
            className="text-lavender"
          />

          <div>

            <p className="text-sm font-medium">
              Your total learning time
            </p>

            <p className="mt-1 text-xs text-muted-text">
              We'll build your plan around this time.
            </p>

          </div>

        </div>

        <p className="text-2xl font-semibold text-lavender">

          {learningHours}h

        </p>

      </div>


      {/* Advanced preferences */}

      <details
        key={hasAdvancedErrors ? 'errors' : 'normal'}
        open={hasAdvancedErrors || undefined}
        className="group rounded-xl border border-divider"
      >

        <summary className="flex cursor-pointer list-none items-center justify-between p-4">

          <div>

            <p className="text-sm font-medium">
              Advanced preferences
            </p>

            <p className="mt-1 text-xs text-muted-text">
              Optional — customize your plan further.
            </p>

          </div>

          <ChevronDown
            size={17}
            className="text-muted-text transition-transform group-open:rotate-180"
          />

        </summary>


        <div className="space-y-5 border-t border-divider p-4">

          <div className="grid gap-4 sm:grid-cols-2">

            <Input
              label="Your name"
              value={profile.developer_name}
              maxLength={100}
              error={errors.developer_name}
              disabled={locked}
              onChange={event =>
                onChange(
                  'developer_name',
                  event.target.value
                )
              }
            />

            <Input
              label="Years of experience"
              type="number"
              min={0}
              max={50}
              step={0.5}
              value={profile.years_of_experience}
              error={errors.years_of_experience}
              disabled={locked}
              onChange={event =>
                onChange(
                  'years_of_experience',
                  event.target.value
                )
              }
            />

          </div>


          <div>

            <Textarea
              label="Technologies you want to learn"
              placeholder="Docker, FastAPI, PostgreSQL"
              rows={3}
              value={toText(
                profile.unfamiliar_technologies
              )}
              disabled={locked}
              onChange={event =>
                onChange(
                  'unfamiliar_technologies',
                  event.target.value
                )
              }
            />

            {renderError('unfamiliar_technologies')}

          </div>


          <div>

            <Textarea
              label="Your learning goals"
              rows={3}
              value={toText(
                profile.learning_objectives,
                '\n'
              )}
              disabled={locked}
              onChange={event =>
                onChange(
                  'learning_objectives',
                  event.target.value
                )
              }
            />

            <p className="mt-1 text-xs text-muted-text">
              Enter one goal per line.
            </p>

            {renderError('learning_objectives')}

          </div>


          <div>

            <Select
              label="How do you prefer to learn?"
              options={LEARNING_PREFERENCES}
              value={profile.learning_preference}
              disabled={locked}
              onChange={event =>
                onChange(
                  'learning_preference',
                  event.target.value
                )
              }
            />

            {renderError('learning_preference')}

          </div>


          <div>

            <Textarea
              label="Specific task you want to understand"
              rows={3}
              maxLength={2000}
              placeholder="For example: Understand how authentication works."
              value={profile.assigned_task ?? ''}
              disabled={locked}
              onChange={event =>
                onChange(
                  'assigned_task',
                  event.target.value
                )
              }
            />

            {renderError('assigned_task')}

          </div>


          <label className="flex cursor-pointer items-start gap-3">

            <input
              type="checkbox"
              checked={refreshProfiles}
              disabled={locked}
              className="mt-1 accent-violet-500"
              onChange={event =>
                setRefreshProfiles(event.target.checked)
              }
            />

            <div>

              <p className="text-sm">
                Refresh project analysis
              </p>

              <p className="mt-1 text-xs text-muted-text">
                Reanalyze the project before creating
                your learning plan.
              </p>

            </div>

          </label>


          {onAnalyzeSkills && (

            <Button
              variant="outline"
              disabled={locked}
              onClick={() => onAnalyzeSkills(options)}
            >

              <ScanSearch size={17} />

              Check what skills I need

            </Button>

          )}

        </div>

      </details>


      {/* Primary action */}

      <Button
        size="lg"
        className="w-full justify-center"
        disabled={locked}
        onClick={() => onGeneratePath(options)}
      >

        <GraduationCap size={19} />

        Create My Learning Plan

        <ArrowRight size={17} />

      </Button>


      <p className="text-center text-xs leading-relaxed text-muted-text">

        When you request an AI report, selected project
        evidence and developer preferences may be sent
        to Groq. Do not enter confidential information
        or credentials.

      </p>

    </Card>

  )

}