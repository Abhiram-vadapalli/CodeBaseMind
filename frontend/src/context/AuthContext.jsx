import {
  createContext,
  useState,
  useEffect,
} from 'react'

import * as authApi from '../api/authApi'

import {
  getSession,
  saveSession,
  clearSession,
  refreshAccessToken,
} from '../utils/authStorage'

export const AuthContext = createContext(null)

export default function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true

    async function restoreSession() {
      try {
        const session = getSession()

        if (!session?.access_token) return

        let currentUser

        try {
          currentUser = await authApi.getCurrentUser(
            session.access_token
          )
        } catch (error) {
          if (error.response?.status !== 401) {
            throw error
          }

          const token = await refreshAccessToken()

          currentUser = await authApi.getCurrentUser(token)
        }

        if (active) setUser(currentUser)
      } catch {
        if (active) {
          clearSession()
          setUser(null)
        }
      } finally {
        if (active) setLoading(false)
      }
    }

    restoreSession()

    return () => {
      active = false
    }
  }, [])

  function acceptSession(session) {
    saveSession(session)
    setUser(session.user)
  }

  async function login(email, password) {
    const session = await authApi.login({
      email,
      password,
    })

    acceptSession(session)

    return session.user
  }

  async function signup(name, email, password) {
    return authApi.signup({
      name,
      email,
      password,
    })
  }

  async function logout() {
    try {
      const session = getSession()

      if (session?.access_token) {
        try {
          await authApi.logout(session.access_token)
        } catch (error) {
          if (error.response?.status !== 401) throw error

          const token = await refreshAccessToken()
          await authApi.logout(token)
        }
      }
    } finally {
      clearSession()
      setUser(null)
    }
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isAuthenticated: Boolean(user),
        login,
        signup,
        logout,
        acceptSession,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}