import axios from 'axios'


export class ApiError extends Error {
  constructor(
    message,
    {
      status = null,
      code = null,
      details = null,
      cancelled = false,
      retryable = false,
    } = {}
  ) {
    super(message)

    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.details = details
    this.cancelled = cancelled
    this.retryable = retryable
  }
}


const STATUS_MESSAGES = {
  400: 'The request contains invalid information.',
  401: 'Authentication is required.',
  403: 'You do not have permission to perform this action.',
  404: 'The requested resource was not found.',
  405: 'This operation is not supported.',
  408: 'The request took too long to complete.',
  409: 'The request conflicts with an existing resource.',
  413: 'The uploaded file exceeds the allowed size.',
  415: 'The submitted file format is not supported.',
  422: 'Please check the submitted information.',
  429: 'Too many requests. Please try again later.',
  500: 'The backend encountered an unexpected error.',
  502: 'An external service is currently unavailable.',
  503: 'The service is temporarily unavailable.',
  504: 'The request exceeded the server time limit.',
}


const RETRYABLE_STATUSES = new Set([
  408,
  429,
  500,
  502,
  503,
  504,
])


function cleanMessage(value, maxLength = 500) {
  if (typeof value !== 'string') {
    return null
  }

  const message = value
    .replace(/\s+/g, ' ')
    .trim()

  return message
    ? message.slice(0, maxLength)
    : null
}


function extractValidationMessage(details) {
  if (!Array.isArray(details)) {
    return null
  }

  const messages = details
    .filter(item =>
      item &&
      typeof item === 'object'
    )
    .slice(0, 5)
    .map(item => {

      const field = Array.isArray(item.loc)
        ? item.loc
            .filter(part =>
              !['body', 'query', 'path'].includes(part)
            )
            .filter(part =>
              typeof part === 'string' ||
              typeof part === 'number'
            )
            .join('.')
        : ''

      const message =
        cleanMessage(item.msg, 200) ||
        'Invalid value'

      return field
        ? `${field}: ${message}`
        : message
    })

  return cleanMessage(
    messages.join('; '),
    1000
  )
}


export function normalizeApiError(error) {

  // Preserve errors that are already normalized.

  if (error instanceof ApiError) {
    return error
  }


  // Request cancellation.

  if (
    axios.isCancel(error) ||
    error?.code === 'ERR_CANCELED' ||
    error?.name === 'AbortError'
  ) {
    return new ApiError(
      'The request was cancelled.',
      {
        code: 'ERR_CANCELED',
        cancelled: true,
        retryable: false,
      }
    )
  }


  // Request timeout.

  if (
    error?.code === 'ECONNABORTED' ||
    error?.code === 'ETIMEDOUT'
  ) {
    return new ApiError(
      'The request timed out. Check the current operation status before retrying.',
      {
        code: error.code,
        retryable: true,
      }
    )
  }


  // Backend HTTP errors.

  if (error?.response) {

    const status = error.response.status

    const details = error.response.data?.detail

    let message =
      STATUS_MESSAGES[status] ||
      'The request could not be completed.'


    // Display structured validation messages.
    // Do not display raw server exceptions.

    if (status === 422) {

      message =
        extractValidationMessage(details) ||
        message

    } else if (
      [400, 404, 409, 413].includes(status)
    ) {

      if (typeof details === 'string') {

        message =
          cleanMessage(details) ||
          message

      } else if (Array.isArray(details)) {

        message =
          extractValidationMessage(details) ||
          message

      } else if (
        details &&
        typeof details.message === 'string'
      ) {

        message =
          cleanMessage(details.message) ||
          message

      }

    }

    return new ApiError(
      message,
      {
        status,

        code: error.code || null,

        details: status >= 500
          ? null
          : details ?? null,

        retryable:
          RETRYABLE_STATUSES.has(status),
      }
    )
  }


  // Backend connection failure.

  if (
    error?.code === 'ERR_NETWORK' ||
    error?.request
  ) {
    return new ApiError(
      'Unable to connect to the backend. Check your connection and backend service availability.',
      {
        code: 'ERR_NETWORK',
        retryable: true,
      }
    )
  }


  // Unexpected application error.

  return new ApiError(
    cleanMessage(error?.message) ||
    'An unexpected error occurred.',
    {
      code: 'UNEXPECTED_ERROR',
    }
  )
}


export function getErrorMessage(error) {
  return normalizeApiError(error).message
}


export function isRequestCancelled(error) {
  return normalizeApiError(error).cancelled
}


export function isRetryableError(error) {
  return normalizeApiError(error).retryable
}


export function getErrorStatus(error) {
  return normalizeApiError(error).status
}


export function isNotFoundError(error) {
  return getErrorStatus(error) === 404
}