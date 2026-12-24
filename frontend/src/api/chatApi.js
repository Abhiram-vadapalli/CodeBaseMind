import apiClient from './client'

import {
  ApiError,
} from '../utils/apiError'

import {
  isValidRepositoryId,
} from '../utils/repositoryNavigation'


const CHAT_TIMEOUT = 180000

const MAX_QUESTION_LENGTH = 2000


export async function askRepository(
  repositoryId,
  query,
  {
    topK = 5,
    signal,
  } = {}
) {

  // Repository validation.

  if (!isValidRepositoryId(repositoryId)) {

    throw new ApiError(
      'Invalid repository ID.',
      {
        status: 400,
        code: 'INVALID_REPOSITORY_ID',
      }
    )

  }


  // Question validation.

  const question =
    typeof query === 'string'
      ? query.trim()
      : ''

  if (!question) {

    throw new ApiError(
      'Question cannot be empty.',
      {
        status: 400,
        code: 'EMPTY_QUESTION',
      }
    )

  }

  if (question.length > MAX_QUESTION_LENGTH) {

    throw new ApiError(
      `Question cannot exceed ${MAX_QUESTION_LENGTH} characters.`,
      {
        status: 400,
        code: 'QUESTION_TOO_LONG',
      }
    )

  }


  // Retrieval configuration validation.

  if (
    !Number.isInteger(topK) ||
    topK < 1 ||
    topK > 20
  ) {

    throw new ApiError(
      'Top K must be between 1 and 20.',
      {
        status: 400,
        code: 'INVALID_TOP_K',
      }
    )

  }


  // Repository intelligence request.

  const response = await apiClient.get(

    `/repositories/${repositoryId}/ask`,

    {
      params: {
        query: question,
        top_k: topK,
      },

      signal,

      timeout: CHAT_TIMEOUT,
    }

  )


  const data = response.data


  // Response validation.

  if (
    !data ||
    typeof data !== 'object' ||
    Array.isArray(data)
  ) {

    throw new ApiError(
      'Invalid response received from the RAG API.',
      {
        code: 'INVALID_API_RESPONSE',
      }
    )

  }


  // Prevent cross-repository response contamination.

  if (data.repository_id !== repositoryId) {

    throw new ApiError(
      'The AI response belongs to a different repository.',
      {
        code: 'REPOSITORY_MISMATCH',
      }
    )

  }


  if (
    typeof data.answer !== 'string' ||
    !data.answer.trim()
  ) {

    throw new ApiError(
      'The AI service returned an empty response.',
      {
        code: 'EMPTY_AI_RESPONSE',
        retryable: true,
      }
    )

  }


  // Normalize optional evidence collections.

  return {

    ...data,

    sources: Array.isArray(data.sources)
      ? data.sources
      : [],

    memory_sources: Array.isArray(data.memory_sources)
      ? data.memory_sources
      : [],

    warnings: Array.isArray(data.warnings)
      ? data.warnings
      : [],

  }

}