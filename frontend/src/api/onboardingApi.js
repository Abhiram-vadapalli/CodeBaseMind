import client from './client'

import {
  ApiError,
} from '../utils/apiError'

import {
  isValidRepositoryId,
} from '../utils/repositoryNavigation'

const ONBOARDING_TIMEOUT = 300000

const REPORT_TIMEOUT = 600000


function getBasePath(repositoryId) {

  if (!isValidRepositoryId(repositoryId)) {

    throw new ApiError(
      'Invalid repository ID.',
      {
        status: 400,
        code: 'INVALID_REPOSITORY_ID',
      }
    )

  }

  return `/repositories/${repositoryId}/onboarding`

}


function validateResponse(data, repositoryId) {

  if (
    !data ||
    typeof data !== 'object' ||
    Array.isArray(data)
  ) {

    throw new ApiError(
      'Invalid onboarding response.',
      {
        code: 'INVALID_API_RESPONSE',
      }
    )

  }

  if (data.repository_id !== repositoryId) {

    throw new ApiError(
      'Onboarding response repository mismatch.',
      {
        code: 'REPOSITORY_MISMATCH',
      }
    )

  }

  return data

}


async function requestProfile(
  repositoryId,
  endpoint,
  {
    method = 'get',
    payload,
    signal,
    timeout = ONBOARDING_TIMEOUT,
  } = {}
) {

  const response = await client.request({

    method,

    url: `${getBasePath(repositoryId)}/${endpoint}`,

    data: payload,

    signal,

    timeout,

  })

  return validateResponse(
    response.data,
    repositoryId
  )

}


// ==========================================
// Technology Detection
// ==========================================

export function detectRepositoryTechnologies(
  repositoryId,
  { signal } = {}
) {

  return requestProfile(
    repositoryId,
    'technologies',
    {
      method: 'post',
      signal,
    }
  )

}


export function getTechnologyProfile(
  repositoryId,
  { signal } = {}
) {

  return requestProfile(
    repositoryId,
    'technologies',
    { signal }
  )

}


// ==========================================
// Architecture Analysis
// ==========================================

export function analyzeRepositoryArchitecture(
  repositoryId,
  {
    refreshTechnology = false,
    signal,
  } = {}
) {

  return requestProfile(
    repositoryId,
    'architecture',
    {
      method: 'post',

      payload: {
        refresh_technology: refreshTechnology,
      },

      signal,
    }
  )

}


export function getArchitectureProfile(
  repositoryId,
  { signal } = {}
) {

  return requestProfile(
    repositoryId,
    'architecture',
    { signal }
  )

}


// ==========================================
// Important Files
// ==========================================

export function identifyImportantFiles(
  repositoryId,
  {
    refreshArchitecture = false,
    signal,
  } = {}
) {

  return requestProfile(
    repositoryId,
    'important-files',
    {
      method: 'post',

      payload: {
        refresh_architecture: refreshArchitecture,
      },

      signal,
    }
  )

}


export function getImportantFileProfile(
  repositoryId,
  { signal } = {}
) {

  return requestProfile(
    repositoryId,
    'important-files',
    { signal }
  )

}


// ==========================================
// Repository Learning Order
// ==========================================

export function generateRepositoryLearningOrder(
  repositoryId,
  {
    refreshProfiles = false,
    maxStageMinutes = 120,
    signal,
  } = {}
) {

  return requestProfile(
    repositoryId,
    'learning-order',
    {
      method: 'post',

      payload: {
        refresh_profiles: refreshProfiles,
        max_stage_minutes: maxStageMinutes,
      },

      signal,
    }
  )

}


export function getRepositoryLearningOrder(
  repositoryId,
  { signal } = {}
) {

  return requestProfile(
    repositoryId,
    'learning-order',
    { signal }
  )

}


// ==========================================
// Developer Skill Gaps
// ==========================================

export function analyzeDeveloperSkillGaps(
  repositoryId,
  developerProfile,
  {
    refreshProfiles = false,
    signal,
  } = {}
) {

  return requestProfile(
    repositoryId,
    'skill-gaps',
    {
      method: 'post',

      payload: {
        developer_profile: developerProfile,
        refresh_profiles: refreshProfiles,
      },

      signal,
    }
  )

}


// ==========================================
// Personalized Learning Path
// ==========================================
export async function generatePersonalizedLearningPath(
  repositoryId,
  developerProfile,
  {
    refreshProfiles = false,
    maxStageMinutes = 120,
    signal,
  } = {}
) {

  const result = await requestProfile(

    repositoryId,

    'learning-path',

    {
      method: 'post',

      payload: {
        developer_profile: developerProfile,
        refresh_profiles: refreshProfiles,
        max_stage_minutes: maxStageMinutes,
      },

      signal,
    }

  )


  if (

    result.status !== 'learning_path_validated' ||

    result.validation?.is_valid !== true ||

    !isValidLearningSchedule(result.daily_schedule)

  ) {

    throw new ApiError(
      'Backend returned an invalid learning path.',
      {
        code: 'INVALID_LEARNING_PATH',
      }
    )

  }

  return result

}
// ==========================================
// AI Onboarding Report
// ==========================================

export async function generateAIOnboardingReport(
  repositoryId,
  developerProfile,
  {
    refreshProfiles = false,
    memoryTopK = 3,
    signal,
  } = {}
) {

  const result = await requestProfile(

    repositoryId,

    'report',

    {
      method: 'post',

      payload: {
        developer_profile: developerProfile,
        refresh_profiles: refreshProfiles,
        memory_top_k: memoryTopK,
      },

      signal,

      timeout: REPORT_TIMEOUT,
    }

  )


  const validStatuses = [

    'onboarding_report_generated',

    'onboarding_report_requires_review',

  ]


  if (

    !validStatuses.includes(result.status) ||

    typeof result.report !== 'string' ||

    !result.report.trim() ||

    !isValidLearningSchedule(result.learning_schedule) ||

    !Array.isArray(result.sources)

  ) {

    throw new ApiError(
      'Invalid AI onboarding report response.',
      {
        code: 'INVALID_ONBOARDING_REPORT',
      }
    )

  }

  return result

}

function isValidLearningSchedule(schedule) {

  return (

    schedule !== null &&

    typeof schedule === 'object' &&

    !Array.isArray(schedule) &&

    Array.isArray(schedule.days) &&

    schedule.days.every(day =>

      day !== null &&

      typeof day === 'object' &&

      !Array.isArray(day) &&

      Number.isInteger(day.day_number) &&

      day.day_number > 0 &&

      Array.isArray(day.sessions)

    )

  )

}