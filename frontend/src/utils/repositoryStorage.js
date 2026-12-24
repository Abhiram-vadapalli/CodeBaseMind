import { getSession } from './authStorage'

const REPOSITORY_ID_PATTERN = /^repo_[a-f0-9]{32}$/

function getStorageKey() {
  const userId = getSession()?.user?.id

  return userId
    ? `codebasemind.${userId}.activeRepositoryId`
    : null
}

export function getSavedRepositoryId() {
  try {
    const key = getStorageKey()

    if (!key) return null

    const id = localStorage.getItem(key)

    return id && REPOSITORY_ID_PATTERN.test(id)
      ? id
      : null
  } catch {
    return null
  }
}

export function saveRepositoryId(repositoryId) {
  try {
    const key = getStorageKey()

    if (!key || !REPOSITORY_ID_PATTERN.test(repositoryId)) {
      return false
    }

    localStorage.setItem(key, repositoryId)

    return true
  } catch {
    return false
  }
}

export function clearSavedRepositoryId() {
  try {
    const key = getStorageKey()

    if (!key) return false

    localStorage.removeItem(key)

    return true
  } catch {
    return false
  }
}