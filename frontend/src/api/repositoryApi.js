
import apiClient from './client'

import { ApiError } from '../utils/apiError'


const REPOSITORY_ID_PATTERN =
  /^repo_[a-f0-9]{32}$/

const MAX_ZIP_SIZE =
  50 * 1024 * 1024


const TIMEOUTS = {
  listing: 120000,
  status: 120000,
  upload: 300000,
  githubImport: 300000,
  parsing: 300000,
  indexing: 600000,
  files: 120000,
}


// --------------------------------------------------
// Validation utilities
// --------------------------------------------------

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

  return repositoryId
}


function validateGithubUrl(repositoryUrl) {
  const value =
    typeof repositoryUrl === 'string'
      ? repositoryUrl.trim()
      : ''

  let url

  try {
    url = new URL(value)
  } catch {
    throw new ApiError(
      'Please enter a valid GitHub repository URL.',
      {
        status: 400,
        code: 'INVALID_GITHUB_URL',
      }
    )
  }

  const pathParts = url.pathname
    .split('/')
    .filter(Boolean)

  if (
    url.protocol !== 'https:' ||
    url.hostname !== 'github.com' ||
    url.username ||
    url.password ||
    url.port ||
    url.search ||
    url.hash ||
    pathParts.length !== 2
  ) {
    throw new ApiError(
      'Use the format https://github.com/owner/repository',
      {
        status: 400,
        code: 'INVALID_GITHUB_URL',
      }
    )
  }

  return value
}


function validateZipFile(file) {
  if (!(file instanceof File)) {
    throw new ApiError(
      'Please select a ZIP archive.',
      {
        status: 400,
        code: 'INVALID_FILE',
      }
    )
  }

  if (!file.name.toLowerCase().endsWith('.zip')) {
    throw new ApiError(
      'Only .zip archives are supported.',
      {
        status: 400,
        code: 'INVALID_FILE_TYPE',
      }
    )
  }

  if (file.size === 0) {
    throw new ApiError(
      'The selected ZIP archive is empty.',
      {
        status: 400,
        code: 'EMPTY_FILE',
      }
    )
  }

  if (file.size > MAX_ZIP_SIZE) {
    throw new ApiError(
      'ZIP archive size must not exceed 50 MB.',
      {
        status: 413,
        code: 'FILE_TOO_LARGE',
      }
    )
  }

  return file
}


function validateResponseObject(
  data,
  operation
) {
  if (
    !data ||
    typeof data !== 'object' ||
    Array.isArray(data)
  ) {
    throw new ApiError(
      `Invalid response received during ${operation}.`,
      {
        code: 'INVALID_API_RESPONSE',
      }
    )
  }

  return data
}


function validateRepositoryResponse(
  repository,
  operation
) {
  validateResponseObject(
    repository,
    operation
  )

  if (
    typeof repository.repository_id !== 'string' ||
    !REPOSITORY_ID_PATTERN.test(
      repository.repository_id
    )
  ) {
    throw new ApiError(
      `Invalid repository response during ${operation}.`,
      {
        code: 'INVALID_API_RESPONSE',
      }
    )
  }

  return repository
}


// --------------------------------------------------
// Repository listing
// --------------------------------------------------

export async function listRepositories(
  { signal } = {}
) {
  const response = await apiClient.get(
    '/repositories',
    {
      signal,
      timeout: TIMEOUTS.listing,
    }
  )

  const data = validateResponseObject(
    response.data,
    'repository listing'
  )

  if (!Array.isArray(data.repositories)) {
    throw new ApiError(
      'The backend returned an invalid repository list.',
      {
        code: 'INVALID_API_RESPONSE',
      }
    )
  }

  data.repositories.forEach((repository) => {
    validateRepositoryResponse(
      repository,
      'repository listing'
    )
  })

  return data
}


// --------------------------------------------------
// Repository processing status
// --------------------------------------------------

export async function getRepositoryStatus(
  repositoryId,
  { signal } = {}
) {
  const id = validateRepositoryId(
    repositoryId
  )

  const response = await apiClient.get(
    `/repositories/${id}/status`,
    {
      signal,
      timeout: TIMEOUTS.status,
    }
  )

  const data = validateRepositoryResponse(
    response.data,
    'repository status retrieval'
  )

  if (
    data.repository_id !== id ||
    typeof data.status !== 'string' ||
    typeof data.is_indexed !== 'boolean'
  ) {
    throw new ApiError(
      'The backend returned an invalid repository status.',
      {
        code: 'INVALID_API_RESPONSE',
      }
    )
  }

  return data
}


// --------------------------------------------------
// GitHub repository import
// --------------------------------------------------

export async function importGithubRepository(
  repositoryUrl,
  branch = '',
  { signal } = {}
) {
  const validatedUrl = validateGithubUrl(
    repositoryUrl
  )

  const body = new URLSearchParams()

  body.append(
    'repo_url',
    validatedUrl
  )

if (typeof branch !== 'string') {

  throw new ApiError(
    'Invalid GitHub branch name.',
    {
      status: 400,
      code: 'INVALID_BRANCH',
    }
  )

}

body.append(
  'branch',
  branch.trim()
)

  const response = await apiClient.post(
    '/repositories/import-github',
    body,
    {
      signal,

      timeout: TIMEOUTS.githubImport,

      headers: {
        'Content-Type':
          'application/x-www-form-urlencoded',
      },
    }
  )

  const data = validateResponseObject(
    response.data,
    'GitHub import'
  )

  validateRepositoryResponse(
    data.repository,
    'GitHub import'
  )

  return data
}


// --------------------------------------------------
// ZIP repository upload
// --------------------------------------------------

export async function uploadRepositoryZip(
  file,
  {
    signal,
    onProgress,
  } = {}
) {
  const validatedFile = validateZipFile(
    file
  )

  const formData = new FormData()

  formData.append(
    'file',
    validatedFile
  )

  const response = await apiClient.post(
    '/repositories/upload',
    formData,
    {
      signal,

      timeout: TIMEOUTS.upload,

      onUploadProgress: (event) => {
        if (
          typeof onProgress !== 'function'
        ) {
          return
        }

        const percentage = event.total
          ? Math.min(
              100,
              Math.round(
                event.loaded * 100 / event.total
              )
            )
          : null

        onProgress({
          loaded: event.loaded,
          total: event.total || null,
          percentage,
        })
      },
    }
  )

  const data = validateResponseObject(
    response.data,
    'ZIP upload'
  )

  validateRepositoryResponse(
    data.repository,
    'ZIP upload'
  )

  return data
}


// --------------------------------------------------
// Repository parsing and chunking
// --------------------------------------------------

export async function parseRepository(
  repositoryId,
  { signal } = {}
) {
  const id = validateRepositoryId(
    repositoryId
  )

  const response = await apiClient.post(
    `/repositories/${id}/parse`,
    null,
    {
      signal,
      timeout: TIMEOUTS.parsing,
    }
  )

  const data = validateResponseObject(
    response.data,
    'repository parsing'
  )

  validateResponseObject(
    data.result,
    'repository parsing result'
  )

  if (
    data.result.repository_id !== id ||
    !Number.isInteger(
      data.result.total_chunks
    ) ||
    data.result.total_chunks < 0
  ) {
    throw new ApiError(
      'The backend returned an invalid parsing result.',
      {
        code: 'INVALID_API_RESPONSE',
      }
    )
  }

  return data
}


// --------------------------------------------------
// Repository embedding generation and indexing
// --------------------------------------------------

export async function indexRepository(
  repositoryId,
  { signal } = {}
) {
  const id = validateRepositoryId(
    repositoryId
  )

  const response = await apiClient.post(
    `/repositories/${id}/index`,
    null,
    {
      signal,
      timeout: TIMEOUTS.indexing,
    }
  )

  const data = validateResponseObject(
    response.data,
    'repository indexing'
  )

  validateResponseObject(
    data.result,
    'repository indexing result'
  )

  if (
    data.result.repository_id !== id ||
    data.result.status !== 'indexed' ||
    !Number.isInteger(
      data.result.indexed_chunks
    ) ||
    data.result.indexed_chunks <= 0
  ) {
    throw new ApiError(
      'The backend returned an invalid indexing result.',
      {
        code: 'INVALID_API_RESPONSE',
      }
    )
  }

  return data
}


// --------------------------------------------------
// Repository source file retrieval
// --------------------------------------------------

export async function getRepositoryFiles(
  repositoryId,
  { signal } = {}
) {
  const id = validateRepositoryId(
    repositoryId
  )

  const response = await apiClient.get(
    `/repositories/${id}/files`,
    {
      signal,
      timeout: TIMEOUTS.files,
    }
  )

  const data = validateResponseObject(
    response.data,
    'repository file retrieval'
  )

  if (
    data.repository_id !== id ||
    !Array.isArray(data.files)
  ) {
    throw new ApiError(
      'The backend returned an invalid file list.',
      {
        code: 'INVALID_API_RESPONSE',
      }
    )
  }

  return data
}

export async function uploadZipWithProgress(
  file,
  {
    signal,
    onUploadProgress,
  } = {}
) {

  const validatedFile = validateZipFile(file)

  const formData = new FormData()

  formData.append(
    'file',
    validatedFile
  )

  const response = await apiClient.post(

    '/repositories/upload',

    formData,

    {
      signal,

      timeout: TIMEOUTS.upload,

      onUploadProgress:
        typeof onUploadProgress === 'function'
          ? onUploadProgress
          : undefined,
    }

  )

  const data = validateResponseObject(
    response.data,
    'ZIP upload'
  )

  validateRepositoryResponse(
    data.repository,
    'ZIP upload'
  )

  return data

}

export async function deleteRepository(
  repositoryId,
  { signal } = {}
) {
  const id = validateRepositoryId(repositoryId)

  const response = await apiClient.delete(
    `/repositories/${id}`,
    {
      signal,
      timeout: 120000,
    }
  )

  const data = validateResponseObject(
    response.data,
    'project removal'
  )

  if (
    data.repository_id !== id ||
    data.status !== 'deleted'
  ) {
    throw new ApiError(
      'Unable to confirm project removal.',
      {
        code: 'INVALID_API_RESPONSE',
      }
    )
  }

  return data
}