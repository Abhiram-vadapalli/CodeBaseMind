import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import useAuth from '../hooks/useAuth'
import { exchangeGithubSession } from '../api/authApi'

import AuthLayout, {
  AuthMessage,
  getErrorMessage,
} from '../components/auth/AuthLayout'

let exchangePromise = null

function exchangeOnce() {
  if (!exchangePromise) {
    exchangePromise = exchangeGithubSession()
  }

  return exchangePromise
}

export default function OAuthCallbackPage() {
  const { acceptSession, loading } = useAuth()
  const navigate = useNavigate()
  const [error, setError] = useState('')

  useEffect(() => {
    if (loading) return

    let active = true

    exchangeOnce()
      .then(session => {
        if (!active) return

        acceptSession(session)
        navigate('/', { replace: true })
      })
      .catch(error => {
        if (active) setError(getErrorMessage(error))
      })

    return () => {
      active = false
    }
  }, [loading, acceptSession, navigate])

  return (
    <AuthLayout
      title="GitHub authentication"
      subtitle="Connecting your GitHub account."
    >
      <AuthMessage error={error} />

      {!error ? (
        <div className="flex flex-col items-center gap-4 py-8">
          <div className="h-10 w-10 animate-spin rounded-full border-4 border-slate-700 border-t-indigo-500" />

          <p className="text-sm text-slate-400">
            Completing authentication...
          </p>
        </div>
      ) : (
        <Link to="/login" className="text-indigo-400">
          Return to login
        </Link>
      )}
    </AuthLayout>
  )
}