import {
  Bug,
  Terminal,
  RotateCcw,
  Square,
  Sparkles,
  ShieldAlert,
} from 'lucide-react'

import {
  Card,
  Button,
  Textarea,
  Badge,
  Alert,
} from '../ui'

import {
  MAX_ERROR_LENGTH,
} from '../../api/bugApi'


// ----------------------------------------
// Example errors
// ----------------------------------------

const EXAMPLE_ERRORS = [

  {
    label: 'KeyError',
    value: "KeyError: 'quality'",
  },

  {
    label: 'TypeError',
    value:
      "TypeError: unsupported operand type(s) for +: 'int' and 'str'",
  },

  {
    label: 'ImportError',
    value:
      "ModuleNotFoundError: No module named 'pandas'",
  },

  {
    label: 'AttributeError',
    value:
      "AttributeError: 'NoneType' object has no attribute 'shape'",
  },

  {
    label: 'ValueError',
    value:
      "ValueError: could not convert string to float: 'unknown'",
  },

]


// ----------------------------------------
// Bug investigation form
// ----------------------------------------

export default function BugForm({

  errorText = '',

  onErrorChange,

  onSubmit,

  onCancel,

  onReset,

  isInvestigating = false,

  disabled = false,

}) {

  const characterCount =
    errorText.length

  const normalizedError =
    errorText.trim()

  const exceedsLimit =
    characterCount > MAX_ERROR_LENGTH

  const canSubmit =

    Boolean(normalizedError) &&

    !exceedsLimit &&

    !disabled &&

    !isInvestigating


  const handleSubmit = event => {

    event.preventDefault()

    if (!canSubmit) return

    onSubmit?.()

  }


  return (

    <Card className="min-w-0">

      {/* Form header */}

      <div className="flex flex-wrap items-start justify-between gap-3">

        <div className="flex items-start gap-3">

          <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border border-brand/20 bg-brand/10">

            <Bug
              size={22}
              className="text-lavender"
            />

          </div>

          <div>

            <h2 className="text-sm font-semibold">
              Report a bug
            </h2>

            <p className="mt-1 text-xs leading-relaxed text-secondary-text">
              Provide an error message, exception or
              stack trace from your repository.
            </p>

          </div>

        </div>

        <Badge variant="brand">
          Repository-aware
        </Badge>

      </div>


      <form
        className="mt-6 space-y-5"
        onSubmit={handleSubmit}
      >

        {/* Error input */}

        <div>

          <div className="mb-2 flex flex-wrap items-center justify-between gap-2">

            <label
              htmlFor="bug-error-text"
              className="flex items-center gap-2 text-xs font-medium"
            >

              <Terminal
                size={15}
                className="text-lavender"
              />

              Error message or stack trace

            </label>

            <span className="text-[10px] text-muted-text">
              Required
            </span>

          </div>


          <Textarea

            id="bug-error-text"

            value={errorText}

            rows={12}

            maxLength={MAX_ERROR_LENGTH}

            spellCheck={false}

            autoComplete="off"

            disabled={
              disabled || isInvestigating
            }

            placeholder={
              "Paste your error or stack trace here...\n\n" +
              "Example:\n" +
              "Traceback (most recent call last):\n" +
              '  File "analysis.py", line 25\n' +
              '    result = df["quality"]\n' +
              "KeyError: 'quality'"
            }

            className="min-h-[260px] resize-y font-mono text-xs leading-relaxed"

            onChange={event =>
              onErrorChange?.(event.target.value)
            }

          />


          <div className="mt-2 flex flex-wrap items-center justify-between gap-2">

            <span className="text-[10px] text-muted-text">
              Include the complete traceback when available.
            </span>

            <span
              className={`text-[10px] tabular-nums ${
                exceedsLimit
                  ? 'text-danger'
                  : characterCount >=
                    MAX_ERROR_LENGTH * 0.9
                    ? 'text-warning'
                    : 'text-muted-text'
              }`}
            >

              {characterCount.toLocaleString()}
              {' / '}
              {MAX_ERROR_LENGTH.toLocaleString()}

            </span>

          </div>

        </div>


        {/* Example errors */}

        <div>

          <p className="mb-3 text-[11px] font-medium text-secondary-text">
            Example errors
          </p>

          <div className="flex flex-wrap gap-2">

            {EXAMPLE_ERRORS.map(example => (

              <Button

                key={example.label}

                size="sm"

                variant="outline"

                disabled={
                  disabled || isInvestigating
                }

                onClick={() =>
                  onErrorChange?.(example.value)
                }

              >

                {example.label}

              </Button>

            ))}

          </div>

          <p className="mt-2 text-[10px] text-muted-text">
            Examples replace the current input and may
            not correspond to an actual repository bug.
          </p>

        </div>


        {/* Input validation */}

        {exceedsLimit && (

          <Alert
            variant="danger"
            title="Error text is too long"
          >

            Reduce the input to a maximum of
            {' '}
            {MAX_ERROR_LENGTH.toLocaleString()}
            {' '}
            characters.

          </Alert>

        )}


        {/* Privacy warning */}

        <div className="flex items-start gap-3 rounded-xl border border-warning/20 bg-warning/5 p-3">

          <ShieldAlert
            size={17}
            className="shrink-0 text-warning"
          />

          <div>

            <p className="text-xs font-medium">
              Protect sensitive information
            </p>

            <p className="mt-1 text-[11px] leading-relaxed text-secondary-text">
              Remove passwords, API keys, access tokens
              and confidential information before submitting.
              Error text and retrieved repository context
              may be sent to the configured AI provider.
            </p>

          </div>

        </div>


        {/* Investigation actions */}

        <div className="flex flex-wrap items-center gap-3">

          {isInvestigating ? (

            <Button
              type="button"
              variant="danger"
              icon={Square}
              onClick={onCancel}
            >

              Cancel investigation

            </Button>

          ) : (

            <Button
              type="submit"
              icon={Sparkles}
              disabled={!canSubmit}
            >

              Investigate bug

            </Button>

          )}


          <Button

            type="button"

            variant="outline"

            icon={RotateCcw}

            disabled={
              isInvestigating || !errorText
            }

            onClick={onReset}

          >

            Reset

          </Button>

        </div>


        <p className="text-[10px] leading-relaxed text-muted-text">
          Investigation is read-only. CodebaseMind
          analyzes indexed repository evidence without
          executing or modifying your source code.
        </p>

      </form>

    </Card>

  )

}