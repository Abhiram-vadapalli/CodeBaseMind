const REPOSITORY_ID_PATTERN = /^repo_[a-f0-9]{32}$/

export const MAX_NAVIGATION_QUESTION_LENGTH = 2000

export const MAX_NAVIGATION_NODE_LENGTH = 2000


export function isValidRepositoryId(repositoryId) {

  return (
    typeof repositoryId === 'string' &&
    REPOSITORY_ID_PATTERN.test(repositoryId)
  )

}


export function isValidNavigationTarget(value) {

  return (
    typeof value === 'string' &&
    value.trim().length > 0 &&
    value.length <= MAX_NAVIGATION_NODE_LENGTH
  )

}


export function normalizeRepositoryPath(value) {

  if (typeof value !== 'string') {
    return ''
  }

  return value
    .replace(/\\/g, '/')
    .replace(/^\.\//, '')
    .trim()

}


export function isRepositoryNavigationMatch(
  state,
  repositoryId
) {

  return (
    isValidRepositoryId(repositoryId) &&
    state?.repositoryId === repositoryId
  )

}


export function openRepositoryWorkspace(
  navigate,
  repositoryId,
  path,
  state = {}
) {

  const supportedPaths = [
    '/',
    '/repositories',
    '/overview',
    '/dependencies',
    '/impact',
    '/bug-investigator',
    '/memory',
    '/onboarding',
  ]

  if (
    typeof navigate !== 'function' ||
    !isValidRepositoryId(repositoryId) ||
    !supportedPaths.includes(path)
  ) {
    return false
  }

  navigate(path, {
    state: {
      ...state,
      repositoryId,
    },
  })

  return true

}


export function openChangeImpact(
  navigate,
  repositoryId,
  node
) {

  if (!isValidNavigationTarget(node?.id)) {
    return false
  }

  return openRepositoryWorkspace(
    navigate,
    repositoryId,
    '/impact',
    {
      targetNode: node.id,
      nodeType: node.node_type,
      filePath: node.file_path || node.id,
      source: 'dependency-graph',
    }
  )

}


export function openRepositoryChat(
  navigate,
  repositoryId,
  question = '',
  source = 'repository-explorer'
) {

  if (typeof question !== 'string') {
    return false
  }

  return openRepositoryWorkspace(
    navigate,
    repositoryId,
    '/',
    {
      suggestedQuestion: question
        .trim()
        .slice(0, MAX_NAVIGATION_QUESTION_LENGTH),

      source,
    }
  )

}


export function openDependencyExplorer(
  navigate,
  repositoryId
) {

  return openRepositoryWorkspace(
    navigate,
    repositoryId,
    '/dependencies',
    {
      source: 'repository-explorer',
    }
  )

}


export function openRepositoryOverview(
  navigate,
  repositoryId
) {

  return openRepositoryWorkspace(
    navigate,
    repositoryId,
    '/overview',
    {
      source: 'repository-management',
    }
  )

}


export function openBugDependencyGraph(
  navigate,
  repositoryId,
  filePath
) {

  if (!isValidNavigationTarget(filePath)) {
    return false
  }

  return openRepositoryWorkspace(
    navigate,
    repositoryId,
    '/dependencies',
    {
      source: 'bug-investigation',
      focusFile: normalizeRepositoryPath(filePath),
    }
  )

}


export function openRepositoryFileGraph(
  navigate,
  repositoryId,
  filePath,
  source = 'repository-explorer'
) {

  if (!isValidNavigationTarget(filePath)) {
    return false
  }

  return openRepositoryWorkspace(
    navigate,
    repositoryId,
    '/dependencies',
    {
      source,
      focusFile: normalizeRepositoryPath(filePath),
    }
  )

}