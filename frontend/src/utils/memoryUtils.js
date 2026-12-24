export const DECISION_STATUSES = [

  'proposed',

  'accepted',

  'rejected',

  'superseded',

  'deprecated',

]


export const DECISION_SOURCE_TYPES = [

  'manual',

  'commit',

  'documentation',

  'ai_inferred',

]


export const DECISION_TRANSITIONS = {

  proposed: ['accepted', 'rejected'],

  accepted: ['superseded', 'deprecated'],

  rejected: [],

  superseded: [],

  deprecated: [],

}


export const DECISION_STATUS_VARIANTS = {

  proposed: 'warning',

  accepted: 'success',

  rejected: 'danger',

  superseded: 'info',

  deprecated: 'default',

}


export const DECISION_LIMITS = {

  title: 255,

  description: 10000,

  rationale: 10000,

  source_reference: 2000,

}


export function getAllowedDecisionStatuses(status) {

  return DECISION_TRANSITIONS[status] || []

}


export function validateDecisionInput(input) {

  const errors = {}

  const title = String(input.title ?? '').trim()

  const description =
    String(input.description ?? '').trim()

  const rationale =
    String(input.rationale ?? '').trim()

  const sourceReference =
    String(input.source_reference ?? '').trim()

  const sourceType =
    input.source_type || 'manual'

  const status =
    input.status || 'proposed'


  if (!title) {

    errors.title = 'Decision title is required.'

  } else if (title.length > DECISION_LIMITS.title) {

    errors.title = 'Maximum 255 characters.'

  }


  if (!description) {

    errors.description = 'Description is required.'

  } else if (
    description.length > DECISION_LIMITS.description
  ) {

    errors.description = 'Maximum 10,000 characters.'

  }


  if (rationale.length > DECISION_LIMITS.rationale) {

    errors.rationale = 'Maximum 10,000 characters.'

  }


  if (
    sourceReference.length >
    DECISION_LIMITS.source_reference
  ) {

    errors.source_reference = 'Maximum 2,000 characters.'

  }


  if (!DECISION_SOURCE_TYPES.includes(sourceType)) {

    errors.source_type = 'Invalid source type.'

  }


  if (!DECISION_STATUSES.includes(status)) {

    errors.status = 'Invalid decision status.'

  }


  if (

    ['commit', 'documentation'].includes(sourceType) &&

    !sourceReference

  ) {

    errors.source_reference =
      'A supporting source reference is required.'

  }


  if (

    sourceType === 'ai_inferred' &&

    status !== 'proposed'

  ) {

    errors.status =
      'AI-inferred decisions must initially be proposed.'

  }


  return {

    valid: Object.keys(errors).length === 0,

    errors,

    payload: {

      title,

      description,

      rationale: rationale || null,

      source_type: sourceType,

      source_reference: sourceReference || null,

      status,

    },

  }

}


export function formatMemoryDate(value) {

  if (!value) return 'Unknown date'

  const date = new Date(value)

  if (Number.isNaN(date.getTime())) {

    return 'Unknown date'

  }

  return new Intl.DateTimeFormat('en-IN', {

    day: 'numeric',

    month: 'short',

    year: 'numeric',

    hour: '2-digit',

    minute: '2-digit',

  }).format(date)

}


export function formatMemoryNumber(value) {

  if (
    value == null ||
    typeof value !== 'number' ||
    !Number.isFinite(value)
  ) {

    return '—'

  }

  return value.toLocaleString('en-IN')

}


export function getMonthlyActivity(analytics) {

  return Object.entries(
    analytics?.monthly_activity || {}
  )

    .sort(([a], [b]) => a.localeCompare(b))

    .map(([month, count]) => ({

      month,

      commits: count,

    }))

}


export function calculateDecisionStatistics(decisions = []) {

  const counts = Object.fromEntries(

    DECISION_STATUSES.map(status => [status, 0])

  )

  for (const decision of decisions) {

    if (
      Object.prototype.hasOwnProperty.call(
        counts,
        decision.status
      )
    ) {

      counts[decision.status] += 1

    }

  }

  return {

    total: decisions.length,

    ...counts,

  }

}


export function formatHistoryReport(result) {

  const sources = (result.sources || [])

    .map((source, index) => {

      if (source.source_type === 'git_commit') {

        return [

          `${index + 1}. Commit: ${source.commit_hash}`,

          `Author: ${source.author || 'Unknown'}`,

          `Message: ${source.message || ''}`,

        ].join('\n')

      }

      if (
        source.source_type === 'development_decision'
      ) {

        return [

          `${index + 1}. Decision #${source.decision_id}`,

          `Title: ${source.title}`,

          `Status: ${source.status}`,

        ].join('\n')

      }

      return `${index + 1}. Unrecognized source type`

    })

    .join('\n\n')


  return [

    '# CodebaseMind — Repository History Report',

    `Exported: ${new Date().toISOString()}`,

    `Repository: ${result.repository_name || result.repository_id}`,

    `Repository ID: ${result.repository_id}`,

    `Analyzed commits: ${result.total_analyzed_commits ?? 'Unknown'}`,

    `Decisions retrieved: ${result.total_decisions_retrieved ?? 'Unknown'}`,

    `Snapshot verified: ${
      result.snapshot_verified === true
        ? 'Yes'
        : result.snapshot_verified === false
          ? 'No'
          : 'Unknown'
    }`,

    '## History Report',

    result.report || 'Report unavailable.',

    '## Evidence References',

    sources || 'No references available.',

    '## Warnings',

    (result.warnings || []).join('\n\n') ||
      'No additional warnings returned.',

    '## Disclaimer',

    'This report summarizes stored repository evidence. It may not represent complete Git history or establish undocumented developer intentions.',

  ].join('\n\n')

}


export function downloadHistoryReport(
  result,
  extension = 'md'
) {

  const format = extension === 'txt'
    ? 'txt'
    : 'md'

  const blob = new Blob(

    [formatHistoryReport(result)],

    {

      type: format === 'md'
        ? 'text/markdown;charset=utf-8'
        : 'text/plain;charset=utf-8',

    }

  )

  const url = URL.createObjectURL(blob)

  const anchor = document.createElement('a')

  anchor.href = url

  anchor.download =
    `CodebaseMind-History-${new Date().toISOString().slice(0, 10)}.${format}`

  document.body.appendChild(anchor)

  anchor.click()

  anchor.remove()

  setTimeout(() => {

    URL.revokeObjectURL(url)

  }, 1000)

}