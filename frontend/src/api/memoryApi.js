import apiClient from './client'

import { ApiError } from "../utils/apiError";
import {

  DECISION_STATUSES,

  validateDecisionInput,

} from '../utils/memoryUtils'


const MEMORY_TIMEOUT = 120000

const LONG_TIMEOUT = 300000


function invalidInput(message) {

  return new ApiError(message, {

    status: 400,

    code: 'INVALID_MEMORY_INPUT',

  })

}


function invalidResponse(message) {

  return new ApiError(message, {

    status: 502,

    code: 'INVALID_MEMORY_RESPONSE',

  })

}


function repositoryPath(repositoryId) {

  if (

    typeof repositoryId !== 'string' ||

    !/^repo_[a-f0-9]{32}$/.test(repositoryId)

  ) {

    throw invalidInput('Invalid repository ID.')

  }

  return `/repositories/${repositoryId}`

}


function validateLimit(limit, max) {

  if (

    !Number.isInteger(limit) ||

    limit < 1 ||

    limit > max

  ) {

    throw invalidInput(
      `Limit must be between 1 and ${max}.`
    )

  }

}


function validateDecisionId(decisionId) {

  if (

    !Number.isSafeInteger(decisionId) ||

    decisionId <= 0

  ) {

    throw invalidInput('Invalid decision ID.')

  }

}


function validateObject(data) {

  if (

    !data ||

    typeof data !== 'object' ||

    Array.isArray(data)

  ) {

    throw invalidResponse(
      'Invalid repository memory response.'
    )

  }

  return data

}


function validateRepositoryResponse(
  data,
  repositoryId
) {

  validateObject(data)

  if (data.repository_id !== repositoryId) {

    throw invalidResponse(
      'Response belongs to another repository.'
    )

  }

  return data

}


function validateDecision(decision, repositoryId) {

  validateRepositoryResponse(
    decision,
    repositoryId
  )

  if (

    !Number.isSafeInteger(decision.decision_id) ||

    decision.decision_id <= 0 ||

    typeof decision.title !== 'string' ||

    typeof decision.description !== 'string' ||

    !DECISION_STATUSES.includes(decision.status)

  ) {

    throw invalidResponse(
      'Invalid development decision response.'
    )

  }

  return decision

}


function validateDecisionList(data, repositoryId) {

  validateRepositoryResponse(data, repositoryId)

  if (!Array.isArray(data.decisions)) {

    throw invalidResponse(
      'Invalid development decision list.'
    )

  }

  data.decisions.forEach(decision =>

    validateDecision(decision, repositoryId)

  )

  return data

}


// ----------------------------------------
// 1. Import Git history
// ----------------------------------------

export async function importGitHistory(
  repositoryId,
  { signal } = {}
) {

  const response = await apiClient.post(

    `${repositoryPath(repositoryId)}/git-history/import`,

    null,

    {

      signal,

      timeout: LONG_TIMEOUT,

    }

  )

  return validateObject(response.data)

}


// ----------------------------------------
// 2. Synchronize repository memory
// ----------------------------------------

export async function syncRepositoryMemory(
  repositoryId,
  { signal } = {}
) {

  const response = await apiClient.post(

    `${repositoryPath(repositoryId)}/memory/sync`,

    null,

    {

      signal,

      timeout: LONG_TIMEOUT,

    }

  )

  return validateObject(response.data)

}


// ----------------------------------------
// 3. Retrieve stored Git history
// ----------------------------------------

export async function getRepositoryHistory(

  repositoryId,

  { limit = 100, signal } = {}

) {

  validateLimit(limit, 1000)

  const response = await apiClient.get(

    `${repositoryPath(repositoryId)}/memory/history`,

    {

      params: { limit },

      signal,

      timeout: MEMORY_TIMEOUT,

    }

  )

  const data = validateRepositoryResponse(

    response.data,

    repositoryId

  )

  if (!Array.isArray(data.commits)) {

    throw invalidResponse(
      'Invalid Git commit list.'
    )

  }

  return data

}


// ----------------------------------------
// 4. Retrieve history analytics
// ----------------------------------------

export async function getRepositoryHistoryAnalytics(

  repositoryId,

  { limit = 100, signal } = {}

) {

  validateLimit(limit, 1000)

  const response = await apiClient.get(

    `${repositoryPath(repositoryId)}/memory/analytics`,

    {

      params: { limit },

      signal,

      timeout: MEMORY_TIMEOUT,

    }

  )

  const data = validateRepositoryResponse(

    response.data,

    repositoryId

  )

  if (

    !Array.isArray(data.timeline) ||

    !Array.isArray(data.contributors) ||

    !Array.isArray(data.most_changed_files) ||

    !Number.isInteger(data.total_analyzed_commits) ||

    data.total_analyzed_commits < 0

  ) {

    throw invalidResponse(
      'Invalid repository analytics response.'
    )

  }

  return data

}


// ----------------------------------------
// 5. Retrieve development decisions
// ----------------------------------------

export async function getRepositoryDecisions(

  repositoryId,

  {

    status = null,

    limit = 100,

    signal,

  } = {}

) {

  validateLimit(limit, 500)

  if (

    status !== null &&

    !DECISION_STATUSES.includes(status)

  ) {

    throw invalidInput('Invalid decision status.')

  }

  const params = { limit }

  if (status !== null) {

    params.status = status

  }

  const response = await apiClient.get(

    `${repositoryPath(repositoryId)}/memory/decisions`,

    {

      params,

      signal,

      timeout: MEMORY_TIMEOUT,

    }

  )

  return validateDecisionList(
    response.data,
    repositoryId
  )

}


// ----------------------------------------
// 6. Create development decision
// ----------------------------------------

export async function createDevelopmentDecision(

  repositoryId,

  input,

  { signal } = {}

) {

  const validation = validateDecisionInput(input)

  if (!validation.valid) {

    throw invalidInput(

      Object.values(validation.errors)[0]

    )

  }

  const response = await apiClient.post(

    `${repositoryPath(repositoryId)}/memory/decisions`,

    validation.payload,

    {

      signal,

      timeout: MEMORY_TIMEOUT,

    }

  )

  const data = validateObject(response.data)

  validateDecision(data.decision, repositoryId)

  return data

}


// ----------------------------------------
// 7. Search development decisions
// ----------------------------------------

export async function searchDevelopmentDecisions(

  repositoryId,

  query,

  { limit = 20, signal } = {}

) {

  validateLimit(limit, 100)

  const normalizedQuery =
    typeof query === 'string'
      ? query.trim()
      : ''

  if (

    !normalizedQuery ||

    normalizedQuery.length > 500

  ) {

    throw invalidInput(
      'Enter a search query of 1–500 characters.'
    )

  }

  const response = await apiClient.get(

    `${repositoryPath(repositoryId)}/memory/decisions/search`,

    {

      params: {

        query: normalizedQuery,

        limit,

      },

      signal,

      timeout: MEMORY_TIMEOUT,

    }

  )

  return validateDecisionList(
    response.data,
    repositoryId
  )

}


// ----------------------------------------
// 8. Retrieve a specific decision
// ----------------------------------------

export async function getDevelopmentDecision(

  repositoryId,

  decisionId,

  { signal } = {}

) {

  validateDecisionId(decisionId)

  const response = await apiClient.get(

    `${repositoryPath(repositoryId)}/memory/decisions/${decisionId}`,

    {

      signal,

      timeout: MEMORY_TIMEOUT,

    }

  )

  return validateDecision(
    response.data,
    repositoryId
  )

}


// ----------------------------------------
// 9. Update decision status
// ----------------------------------------

export async function updateDevelopmentDecisionStatus(

  repositoryId,

  decisionId,

  newStatus,

  { signal } = {}

) {

  validateDecisionId(decisionId)

  if (!DECISION_STATUSES.includes(newStatus)) {

    throw invalidInput('Invalid decision status.')

  }

  const response = await apiClient.patch(

    `${repositoryPath(repositoryId)}/memory/decisions/${decisionId}/status`,

    {

      new_status: newStatus,

    },

    {

      signal,

      timeout: MEMORY_TIMEOUT,

    }

  )

  const data = validateObject(response.data)

  validateDecision(data.decision, repositoryId)

  if (

    data.decision.decision_id !== decisionId ||

    data.decision.status !== newStatus

  ) {

    throw invalidResponse(
      'Unexpected decision status response.'
    )

  }

  return data

}


// ----------------------------------------
// 10. Generate AI history report
// ----------------------------------------

export async function generateHistoryReport(

  repositoryId,

  { limit = 100, signal } = {}

) {

  validateLimit(limit, 1000)

  const response = await apiClient.post(

    `${repositoryPath(repositoryId)}/memory/report`,

    { limit },

    {

      signal,

      timeout: LONG_TIMEOUT,

    }

  )

  const data = validateRepositoryResponse(

    response.data,

    repositoryId

  )

  if (

    !['success', 'no_evidence'].includes(data.status) ||

    typeof data.report !== 'string' ||

    !Array.isArray(data.sources) ||

    !Array.isArray(data.warnings)

  ) {

    throw invalidResponse(
      'Invalid AI history report response.'
    )

  }

  return data

}