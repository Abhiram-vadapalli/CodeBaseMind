import apiClient from './client'

import {
  ApiError,
} from '../utils/apiError'


export const MAX_ERROR_LENGTH = 15000

const BUG_REQUEST_TIMEOUT = 300000

const REPOSITORY_ID_PATTERN =
  /^repo_[a-f0-9]{32}$/


// ----------------------------------------
// Validate repository ID
// ----------------------------------------

function validateRepositoryId(repositoryId) {

  if (
    typeof repositoryId !== 'string' ||
    !REPOSITORY_ID_PATTERN.test(repositoryId)
  ) {

    throw new ApiError(
      'Invalid repository ID.',
      {
        status: 400,
        code: 'INVALID_REPOSITORY_ID',
      }
    )

  }

}


// ----------------------------------------
// Validate submitted error
// ----------------------------------------

function validateErrorText(errorText) {

  if (typeof errorText !== 'string') {

    throw new ApiError(
      'Error text must be a string.',
      {
        status: 400,
        code: 'INVALID_ERROR_TEXT',
      }
    )

  }

  const normalizedError = errorText.trim()

  if (!normalizedError) {

    throw new ApiError(
      'Enter an error message or stack trace.',
      {
        status: 400,
        code: 'EMPTY_ERROR_TEXT',
      }
    )

  }

  if (normalizedError.length > MAX_ERROR_LENGTH) {

    throw new ApiError(
      `Error text must not exceed ${MAX_ERROR_LENGTH} characters.`,
      {
        status: 400,
        code: 'ERROR_TEXT_TOO_LONG',
      }
    )

  }

  return normalizedError

}


// ----------------------------------------
// Invalid backend response
// ----------------------------------------

function invalidResponse(message) {

  return new ApiError(
    message,
    {
      status: 502,
      code: 'INVALID_BUG_RESPONSE',
    }
  )

}


// ----------------------------------------
// Validate optional count fields
// ----------------------------------------

function validateCount(value, fieldName) {

  if (value == null) {
    return null
  }

  if (
    !Number.isInteger(value) ||
    value < 0
  ) {

    throw invalidResponse(
      `Invalid ${fieldName} in investigation response.`
    )

  }

  return value

}


// ----------------------------------------
// Validate investigation response
// ----------------------------------------

function validateBugResponse(
  data,
  repositoryId
) {

  if (
    !data ||
    typeof data !== 'object' ||
    Array.isArray(data)
  ) {

    throw invalidResponse(
      'Invalid bug investigation response.'
    )

  }

  if (data.repository_id !== repositoryId) {

    throw invalidResponse(
      'Investigation response belongs to another repository.'
    )

  }

  if (
    !data.parsed_error ||
    typeof data.parsed_error !== 'object' ||
    Array.isArray(data.parsed_error)
  ) {

    throw invalidResponse(
      'Parsed error information is missing or invalid.'
    )

  }

  if (typeof data.ai_report !== 'string') {

    throw invalidResponse(
      'AI investigation report is missing or invalid.'
    )

  }

  if (!Array.isArray(data.relevant_files)) {

    throw invalidResponse(
      'Relevant files information is invalid.'
    )

  }

  if (!Array.isArray(data.sources)) {

    throw invalidResponse(
      'Investigation source references are invalid.'
    )

  }

  if (
    data.sources.some(source =>
      !source ||
      typeof source !== 'object' ||
      Array.isArray(source)
    )
  ) {

    throw invalidResponse(
      'One or more source references are invalid.'
    )

  }

  if (
    data.dependency_graph_available != null &&
    typeof data.dependency_graph_available !== 'boolean'
  ) {

    throw invalidResponse(
      'Dependency graph availability is invalid.'
    )

  }

  if (
    data.search_query != null &&
    typeof data.search_query !== 'string'
  ) {

    throw invalidResponse(
      'Investigation search query is invalid.'
    )

  }

  const totalRelevantChunks = validateCount(
    data.total_relevant_chunks,
    'relevant chunk count'
  )

  const totalRelatedDependencies = validateCount(
    data.total_related_dependencies,
    'related dependency count'
  )

  return {

    ...data,

    total_relevant_chunks:
      totalRelevantChunks,

    total_related_dependencies:
      totalRelatedDependencies,

    dependency_graph_available:
      data.dependency_graph_available ?? null,

    search_query:
      data.search_query ?? null,

    sources: data.sources.map(source => ({

      ...source,

      matched_by: Array.isArray(source.matched_by)
        ? source.matched_by
        : [],

    })),

  }

}


// ----------------------------------------
// Investigate repository bug
// ----------------------------------------

export async function investigateRepositoryBug(

  repositoryId,

  errorText,

  { signal } = {}

) {

  validateRepositoryId(repositoryId)

  const normalizedError =
    validateErrorText(errorText)

  const response = await apiClient.post(

    `/repositories/${repositoryId}/bug-investigation`,

    {
      error_text: normalizedError,
    },

    {
      signal,
      timeout: BUG_REQUEST_TIMEOUT,
    }

  )

  return validateBugResponse(
    response.data,
    repositoryId
  )

}
