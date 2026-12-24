// ==========================================
// Developer Profile Configuration
// ==========================================

export const EXPERIENCE_LEVELS = [

  { value: 'beginner', label: 'Beginner' },

  { value: 'intermediate', label: 'Intermediate' },

  { value: 'advanced', label: 'Advanced' },

]


export const DEVELOPER_ROLES = [

  {
    value: 'general_developer',
    label: 'General Developer',
  },

  {
    value: 'backend_developer',
    label: 'Backend Developer',
  },

  {
    value: 'frontend_developer',
    label: 'Frontend Developer',
  },

  {
    value: 'full_stack_developer',
    label: 'Full Stack Developer',
  },

  {
    value: 'ai_ml_engineer',
    label: 'AI / ML Engineer',
  },

  {
    value: 'data_scientist',
    label: 'Data Scientist',
  },

  {
    value: 'data_analyst',
    label: 'Data Analyst',
  },

  {
    value: 'devops_engineer',
    label: 'DevOps Engineer',
  },

  {
    value: 'qa_engineer',
    label: 'QA Engineer',
  },

]


export const LEARNING_PREFERENCES = [

  {
    value: 'hands_on',
    label: 'Hands-on Learning',
  },

  {
    value: 'documentation',
    label: 'Documentation First',
  },

  {
    value: 'balanced',
    label: 'Balanced Learning',
  },

]


export const DEFAULT_DEVELOPER_PROFILE = {

  developer_name: 'Developer',

  experience_level: 'beginner',

  target_role: 'general_developer',

  years_of_experience: 0,

  known_technologies: [],

  unfamiliar_technologies: [],

  learning_objectives: [
    'Understand the repository architecture',
  ],

  available_days: 7,

  hours_per_day: 2,

  learning_preference: 'balanced',

  assigned_task: '',

}


export function createDefaultDeveloperProfile() {

  return {

    ...DEFAULT_DEVELOPER_PROFILE,

    known_technologies: [],

    unfamiliar_technologies: [],

    learning_objectives: [
      ...DEFAULT_DEVELOPER_PROFILE.learning_objectives,
    ],

  }

}


// ==========================================
// Technology and Objective Normalization
// ==========================================

export function normalizeTechnologies(value) {

  const items = Array.isArray(value)
    ? value
    : typeof value === 'string'
      ? value.split(/[,\n]/)
      : []

  const seen = new Set()

  const result = []

  for (const item of items) {

    if (typeof item !== 'string') continue

    const technology = item.trim()

    if (!technology) continue

    const key = technology.toLowerCase()

    if (seen.has(key)) continue

    seen.add(key)

    result.push(technology)

  }

  return result

}


export function normalizeObjectives(value) {

  const items = Array.isArray(value)
    ? value
    : typeof value === 'string'
      ? value.split('\n')
      : []

  return items

    .filter(item => typeof item === 'string')

    .map(item => item.trim())

    .filter(Boolean)

}


// ==========================================
// Learning Time
// ==========================================

export function calculateLearningHours(profile) {

  const days = Number(profile?.available_days)

  const hours = Number(profile?.hours_per_day)

  if (
    !Number.isInteger(days) ||
    days < 1 ||
    days > 90 ||
    !Number.isFinite(hours) ||
    hours < 0.5 ||
    hours > 12
  ) {

    return 0

  }

  return Math.round(days * hours * 100) / 100

}


// ==========================================
// Developer Profile Validation
// ==========================================

export function validateDeveloperProfile(input) {

  const profile = input || {}

  const errors = {}

  const developerName =
    String(profile.developer_name ?? '').trim()

  const years = Number(profile.years_of_experience)

  const days = Number(profile.available_days)

  const hours = Number(profile.hours_per_day)

  const known = normalizeTechnologies(
    profile.known_technologies
  )

  const unfamiliar = normalizeTechnologies(
    profile.unfamiliar_technologies
  )

  const objectives = normalizeObjectives(
    profile.learning_objectives
  )

  const assignedTask =
    String(profile.assigned_task ?? '').trim()


  if (!developerName || developerName.length > 100) {

    errors.developer_name =
      'Enter a name between 1 and 100 characters.'

  }


  if (
    !EXPERIENCE_LEVELS.some(
      item => item.value === profile.experience_level
    )
  ) {

    errors.experience_level =
      'Select a valid experience level.'

  }


  if (
    !DEVELOPER_ROLES.some(
      item => item.value === profile.target_role
    )
  ) {

    errors.target_role = 'Select a valid developer role.'

  }


  if (
    profile.years_of_experience === '' ||
    profile.years_of_experience == null ||
    !Number.isFinite(years) ||
    years < 0 ||
    years > 50
  ) {

    errors.years_of_experience =
      'Experience must be between 0 and 50 years.'

  }


  if (
    known.length > 50 ||
    known.some(item => item.length > 100)
  ) {

    errors.known_technologies =
      'Enter up to 50 technologies, each within 100 characters.'

  }


  if (
    unfamiliar.length > 50 ||
    unfamiliar.some(item => item.length > 100)
  ) {

    errors.unfamiliar_technologies =
      'Enter up to 50 technologies, each within 100 characters.'

  }


  const knownSet = new Set(

    known.map(item => item.toLowerCase())

  )


  const overlapping = unfamiliar.filter(

    item => knownSet.has(item.toLowerCase())

  )


  if (overlapping.length) {

    errors.unfamiliar_technologies =

      `Technologies cannot appear in both lists: ${overlapping.join(', ')}`

  }


  if (
    objectives.length < 1 ||
    objectives.length > 10 ||
    objectives.some(item => item.length > 500)
  ) {

    errors.learning_objectives =
      'Enter 1–10 objectives, each within 500 characters.'

  }


  if (
    !Number.isInteger(days) ||
    days < 1 ||
    days > 90
  ) {

    errors.available_days =
      'Available days must be an integer from 1 to 90.'

  }


  if (
    !Number.isFinite(hours) ||
    hours < 0.5 ||
    hours > 12
  ) {

    errors.hours_per_day =
      'Learning time must be between 0.5 and 12 hours per day.'

  }


  if (
    !LEARNING_PREFERENCES.some(
      item => item.value === profile.learning_preference
    )
  ) {

    errors.learning_preference =
      'Select a valid learning preference.'

  }


  if (assignedTask.length > 2000) {

    errors.assigned_task =
      'Assigned task cannot exceed 2000 characters.'

  }


  return {

    valid: Object.keys(errors).length === 0,

    errors,

    payload: {

      developer_name: developerName,

      experience_level: profile.experience_level,

      target_role: profile.target_role,

      years_of_experience: years,

      known_technologies: known,

      unfamiliar_technologies: unfamiliar,

      learning_objectives: objectives,

      available_days: days,

      hours_per_day: hours,

      learning_preference: profile.learning_preference,

      assigned_task: assignedTask || null,

    },

  }

}


// ==========================================
// Display Formatting
// ==========================================

export function formatOnboardingLabel(value) {

  return String(value ?? '')

    .replaceAll('_', ' ')

    .replace(/\b\w/g, character =>
      character.toUpperCase()
    )

}


export function formatLearningMinutes(value) {

  if (
    value == null ||
    !Number.isFinite(Number(value)) ||
    Number(value) < 0
  ) {

    return 'Unavailable'

  }

  const minutes = Math.round(Number(value))

  const hours = Math.floor(minutes / 60)

  const remaining = minutes % 60

  if (!hours) return `${remaining}m`

  if (!remaining) return `${hours}h`

  return `${hours}h ${remaining}m`

}


// ==========================================
// AI Report Export
// ==========================================

export function formatOnboardingReport(result) {

  if (!result) return ''

  const profile = result.developer_profile || {}

  const warnings = Array.isArray(result.warnings)
    ? result.warnings
    : []

  const limitations = Array.isArray(result.limitations)
    ? result.limitations
    : []

  const sources = Array.isArray(result.sources)
    ? result.sources
    : []

  return [

    '# CodebaseMind — Personalized Developer Onboarding',

    `Repository: ${result.repository_id}`,

    `Generated: ${result.generated_at || 'Unavailable'}`,

    `Status: ${result.status}`,

    '## Developer Profile',

    `Developer: ${profile.developer_name || 'Developer'}`,

    `Role: ${formatOnboardingLabel(profile.target_role)}`,

    `Experience: ${formatOnboardingLabel(profile.experience_level)}`,

    `Learning budget: ${profile.total_learning_hours ?? 'Unavailable'} hours`,

    '## AI Configuration',

    `Provider: ${result.llm_configuration?.provider || 'Unavailable'}`,

    `Model: ${result.llm_configuration?.model || 'Unavailable'}`,

    '## AI Report',

    result.report || 'No report available.',

    '## Historical Evidence',

    ...sources.map(source =>

      `- ${source.source_type || 'Source'}: ${source.source_id ?? 'Unavailable'}`

    ),

    '## Warnings',

    ...warnings.map(item => `- ${item}`),

    '## Limitations',

    ...limitations.map(item => `- ${item}`),

    'The deterministic learning schedule is the authoritative learning plan.',

  ].join('\n\n')

}


export function downloadOnboardingReport(
  result,
  extension = 'md'
) {

  if (!result) return

  const fileExtension = extension === 'txt'
    ? 'txt'
    : 'md'

  const content = formatOnboardingReport(result)

  const blob = new Blob(
    [content],
    {
      type: 'text/plain;charset=utf-8',
    }
  )

  const url = URL.createObjectURL(blob)

  const anchor = document.createElement('a')

  const date = new Date().toISOString().slice(0, 10)

  anchor.href = url

  anchor.download =
    `codebasemind-onboarding-${date}.${fileExtension}`

  document.body.appendChild(anchor)

  anchor.click()

  anchor.remove()

  setTimeout(() => URL.revokeObjectURL(url), 1000)

}