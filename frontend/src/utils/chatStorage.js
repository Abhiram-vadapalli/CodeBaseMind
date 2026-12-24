import { getSession } from './authStorage'

const MAX_MESSAGES = 100

function getStorageKey() {
  const userId = getSession()?.user?.id

  return userId
    ? `codebasemind.${userId}.chatHistory.v1`
    : null
}

export function loadChatHistory() {
  try {
    const key = getStorageKey()

    if (!key) return {}

    const stored = localStorage.getItem(key)

    if (!stored) return {}

    const parsed = JSON.parse(stored)

    if (
      !parsed ||
      typeof parsed !== 'object' ||
      Array.isArray(parsed)
    ) {
      return {}
    }

    return Object.fromEntries(
      Object.entries(parsed).filter(
        ([id, messages]) =>
          /^repo_[a-f0-9]{32}$/.test(id) &&
          Array.isArray(messages)
      )
    )
  } catch {
    return {}
  }
}

export function saveChatHistory(history) {
  try {
    const key = getStorageKey()

    if (!key) return false

    const limitedHistory = Object.fromEntries(
      Object.entries(history)
        .filter(
          ([id, messages]) =>
            /^repo_[a-f0-9]{32}$/.test(id) &&
            Array.isArray(messages)
        )
        .map(([id, messages]) => [
          id,
          messages.slice(-MAX_MESSAGES),
        ])
    )

    localStorage.setItem(
      key,
      JSON.stringify(limitedHistory)
    )

    return true
  } catch {
    return false
  }
}