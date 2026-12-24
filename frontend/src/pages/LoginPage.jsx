
import { useState } from 'react'

import {
  Link,
  Navigate,
  useNavigate,
} from 'react-router-dom'

import {
  GitFork as Github,
  Eye,
  EyeOff,
} from 'lucide-react'

import useAuth from '../hooks/useAuth'
import { githubLogin } from '../api/authApi'

import AuthLayout, {
  inputClass,
  buttonClass,
  AuthMessage,
  getErrorMessage,
} from '../components/auth/AuthLayout'


export default function LoginPage() {

  const { login, user } = useAuth()

  const navigate = useNavigate()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)


  async function handleSubmit(event) {

    event.preventDefault()

    if (busy) return

    setError('')
    setBusy(true)

    try {

      await login(
        email.trim().toLowerCase(),
        password
      )

      navigate('/', {
        replace: true,
      })

    } catch (error) {

      setError(getErrorMessage(error))

    } finally {

      setBusy(false)

    }

  }


  if (user) {

    return <Navigate to="/" replace />

  }


  return (

    <AuthLayout
      title="Welcome back"
      subtitle="Sign in to your intelligent coding workspace."
    >

      <AuthMessage error={error} />


      <form
        onSubmit={handleSubmit}
        className="space-y-5"
      >

        <div>

          <label
            htmlFor="email"
            className="mb-2 block text-sm font-medium text-slate-300"
          >
            Email address
          </label>

          <input
            id="email"
            type="email"
            autoComplete="email"
            className={inputClass}
            placeholder="you@example.com"
            value={email}
            onChange={e => setEmail(e.target.value)}
            required
          />

        </div>


        <div>

          <label
            htmlFor="password"
            className="mb-2 block text-sm font-medium text-slate-300"
          >
            Password
          </label>

          <div className="relative">

            <input
              id="password"
              type={showPassword ? 'text' : 'password'}
              autoComplete="current-password"
              placeholder="Enter your password"
              className={`${inputClass} pr-12`}
              value={password}
              onChange={e => setPassword(e.target.value)}
              required
            />

            <button
              type="button"
              aria-label={showPassword
                ? 'Hide password'
                : 'Show password'}
              onClick={() => setShowPassword(
                previous => !previous
              )}
              className="absolute right-4 top-4 text-slate-400 hover:text-white"
            >
              {showPassword
                ? <EyeOff size={18} />
                : <Eye size={18} />}
            </button>

          </div>

        </div>


        <div className="text-right">

          <Link
            to="/forgot-password"
            className="text-sm text-indigo-400 hover:text-indigo-300"
          >
            Forgot password?
          </Link>

        </div>


        <button
          type="submit"
          disabled={busy}
          className={buttonClass}
        >
          {busy ? 'Signing in...' : 'Sign in'}
        </button>

      </form>


      <div className="my-6 flex items-center gap-3">

        <div className="h-px flex-1 bg-slate-700" />

        <span className="text-xs text-slate-500">
          OR CONTINUE WITH
        </span>

        <div className="h-px flex-1 bg-slate-700" />

      </div>


      <button
        type="button"
        onClick={githubLogin}
        disabled={busy}
        className="flex w-full items-center justify-center gap-3 rounded-xl border border-slate-700 bg-white/5 py-3 transition hover:bg-white/10"
      >

        <Github size={20} />

        Continue with GitHub

      </button>


      <p className="mt-7 text-center text-sm text-slate-400">

        Don't have an account?{' '}

        <Link
          to="/signup"
          className="font-medium text-indigo-400 hover:text-indigo-300"
        >
          Create account
        </Link>

      </p>

    </AuthLayout>

  )

}
