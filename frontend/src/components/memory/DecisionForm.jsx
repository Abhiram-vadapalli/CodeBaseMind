import { useState } from 'react'
import { Plus, Save } from 'lucide-react'

import {
  Card,
  Button,
  Input,
  Textarea,
  Select,
  Alert,
} from '../ui'

import {
  DECISION_STATUSES,
  DECISION_SOURCE_TYPES,
  validateDecisionInput,
} from '../../utils/memoryUtils'


const INITIAL_FORM = {
  title: '',
  description: '',
  rationale: '',
  source_type: 'manual',
  source_reference: '',
  status: 'proposed',
}


export default function DecisionForm({
  onCreate,
  busy = false,
  creating = false,
  onCancel,
}) {

  const [form, setForm] = useState(INITIAL_FORM)
  const [errors, setErrors] = useState({})


  const updateField = (field, value) => {

    setForm(previous => ({

      ...previous,

      [field]: value,

      ...(field === 'source_type' &&
        value === 'ai_inferred'
          ? { status: 'proposed' }
          : {}),

    }))

    setErrors(previous => ({
      ...previous,
      [field]: undefined,
    }))

  }


  const handleSubmit = async event => {

    event.preventDefault()

    if (busy) return

    const validation = validateDecisionInput(form)

    setErrors(validation.errors)

    if (!validation.valid) return

    const result = await onCreate(validation.payload)

    if (result?.createdDecision) {

      setForm(INITIAL_FORM)

      setErrors({})

      onCancel?.()

    }

  }


  return (

    <Card>

      <div className="flex items-center gap-2">

        <Plus size={20} className="text-lavender" />

        <h2 className="text-sm font-semibold">

          Record development decision

        </h2>

      </div>

      <p className="mt-2 text-xs text-secondary-text">

        Document architectural choices, technical decisions
        and their supporting rationale.

      </p>


      <form
        className="mt-5 space-y-4"
        onSubmit={handleSubmit}
      >

        <Input
          label="Decision title"
          placeholder="Example: Use FastAPI for backend services"
          value={form.title}
          maxLength={255}
          error={errors.title}
          disabled={busy}
          required
          onChange={event =>
            updateField('title', event.target.value)
          }
        />


        <Textarea
          label="Description"
          placeholder="Describe the decision and its context..."
          value={form.description}
          maxLength={10000}
          rows={4}
          error={errors.description}
          disabled={busy}
          required
          onChange={event =>
            updateField('description', event.target.value)
          }
        />


        <Textarea
          label="Rationale (optional)"
          placeholder="Why was this decision made? What alternatives were considered?"
          value={form.rationale}
          maxLength={10000}
          rows={4}
          error={errors.rationale}
          disabled={busy}
          onChange={event =>
            updateField('rationale', event.target.value)
          }
        />


        <div className="grid gap-4 sm:grid-cols-2">

          <Select
            label="Source type"
            value={form.source_type}
            disabled={busy}
            options={DECISION_SOURCE_TYPES.map(type => ({

              value: type,

              label: type.replaceAll('_', ' '),

            }))}
            onChange={event =>
              updateField('source_type', event.target.value)
            }
          />


          <Select
            label="Initial status"
            value={form.status}
            disabled={
              busy ||
              form.source_type === 'ai_inferred'
            }
            options={DECISION_STATUSES.map(status => ({

              value: status,

              label: status,

            }))}
            onChange={event =>
              updateField('status', event.target.value)
            }
          />

        </div>


        <Input
          label={
            ['commit', 'documentation'].includes(form.source_type)
              ? 'Supporting source reference'
              : 'Source reference (optional)'
          }
          placeholder="Commit hash, documentation path or reference"
          value={form.source_reference}
          maxLength={2000}
          error={errors.source_reference}
          disabled={busy}
          required={
            ['commit', 'documentation'].includes(form.source_type)
          }
          onChange={event =>
            updateField('source_reference', event.target.value)
          }
        />


        {form.source_type === 'ai_inferred' && (

          <Alert
            variant="warning"
            title="Human review required"
          >

            AI-inferred decisions must initially have
            proposed status. Review the supporting evidence
            before accepting them.

          </Alert>

        )}


        {(errors.status || errors.source_type) && (

          <Alert variant="danger" title="Invalid decision">

            {errors.status || errors.source_type}

          </Alert>

        )}


        <div className="flex flex-wrap justify-end gap-2">

          <Button
            variant="outline"
            disabled={busy}
            onClick={onCancel}
          >

            Cancel

          </Button>

          <Button
            type="submit"
            icon={Save}
            loading={creating}
            disabled={busy}
          >

            Save decision

          </Button>

        </div>

      </form>

    </Card>

  )

}