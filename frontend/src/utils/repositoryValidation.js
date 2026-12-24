
export function validateGithubRepositoryUrl(value) {
  const input =
    typeof value === 'string'
      ? value.trim()
      : ''

  if (!input) {
    return {
      valid: false,
      error: 'Repository URL is required.',
    }
  }

  let url

  try {
    url = new URL(input)
  } catch {
    return {
      valid: false,
      error: 'Enter a valid GitHub repository URL.',
    }
  }

  const parts = url.pathname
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
    parts.length !== 2
  ) {
    return {
      valid: false,
      error:
        'Use https://github.com/owner/repository',
    }
  }

  const owner = parts[0]

  const repository = parts[1]
    .replace(/\.git$/, '')

  const ownerPattern =
    /^[a-zA-Z0-9-]+$/

  const repositoryPattern =
    /^[a-zA-Z0-9_.-]+$/

  if (
    !ownerPattern.test(owner) ||
    !repositoryPattern.test(repository) ||
    repository === '.' ||
    repository === '..'
  ) {
    return {
      valid: false,
      error: 'Invalid GitHub owner or repository name.',
    }
  }

  return {
    valid: true,
    error: '',
    owner,
    repository,
    normalizedUrl:
      `https://github.com/${owner}/${repository}`,
  }
}


export function validateGithubBranch(value) {
  const branch =
    typeof value === 'string'
      ? value.trim()
      : ''

  if (!branch) {
    return {
      valid: true,
      error: '',
      branch: '',
    }
  }

  if (
    branch.length > 255 ||
    /[\s\x00-\x1f\x7f~^:?*[\]\\]/.test(branch) ||
    branch.includes('..') ||
    branch.includes('@{') ||
    branch.includes('//') ||
    branch.startsWith('/') ||
    branch.endsWith('/') ||
    branch.endsWith('.') ||
    branch === '@' ||
    branch === 'HEAD' ||
    branch.startsWith('-') ||
    branch.split('/').some(
      (part) =>
        part.startsWith('.') ||
        part.endsWith('.lock')
    )
  ) {
    return {
      valid: false,
      error: 'Enter a valid Git branch name.',
    }
  }

  return {
    valid: true,
    error: '',
    branch,
  }
}

export const MAX_ZIP_SIZE =
  50 * 1024 * 1024


export function validateZipFile(file) {

  if (!file) {
    return {
      valid: false,
      error: 'Please select a ZIP archive.',
    }
  }

  if (!file.name.toLowerCase().endsWith('.zip')) {
    return {
      valid: false,
      error: 'Only ZIP archives are supported.',
    }
  }

  if (file.size === 0) {
    return {
      valid: false,
      error: 'The selected ZIP file is empty.',
    }
  }

  if (file.size > MAX_ZIP_SIZE) {
    return {
      valid: false,
      error: 'ZIP archive must not exceed 50 MB.',
    }
  }

  return {
    valid: true,
    error: '',
  }
}


export function formatFileSize(bytes) {

  if (
    !Number.isFinite(bytes) ||
    bytes < 0
  ) {
    return 'Unknown'
  }

  if (bytes === 0) {
    return '0 Bytes'
  }

  const units = [
    'Bytes',
    'KB',
    'MB',
    'GB',
  ]

  const index = Math.min(
    Math.floor(Math.log(bytes) / Math.log(1024)),
    units.length - 1
  )

  const size =
    bytes / Math.pow(1024, index)

  return `${Number(size.toFixed(2))} ${units[index]}`
}
