import { refreshSession } from '../api/authApi'

const KEY = 'codebasemind.auth'

let refreshPromise = null

export function getSession() {
  try {
    return JSON.parse(sessionStorage.getItem(KEY))
  } catch {
    return null
  }
}

export function saveSession(session) {
  sessionStorage.setItem(KEY, JSON.stringify(session))
}

export function clearSession() {
  sessionStorage.removeItem(KEY)
}

export function refreshAccessToken() {
  if (!refreshPromise) {
    refreshPromise = (async () => {
      const session = getSession()

      if (!session?.refresh_token) {
        throw new Error('Session expired')
      }

      const updated = await refreshSession(
        session.refresh_token
      )

      if (
        getSession()?.refresh_token !==
        session.refresh_token
      ) {
        throw new Error('Session changed')
      }

      saveSession(updated)

      return updated.access_token
    })().finally(() => {
      refreshPromise = null
    })
  }

  return refreshPromise
}