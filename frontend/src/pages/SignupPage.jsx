
import { useState, useEffect } from 'react'

import {
  Link,
  useNavigate,
  useSearchParams,
} from 'react-router-dom'

import {
  GitFork as Github,
  Mail,
  CheckCircle,
  Eye,
  EyeOff,
} from 'lucide-react'

import useAuth from '../hooks/useAuth'

import {
  githubLogin,
  verifyEmail,
  resendVerification,
} from '../api/authApi'

import AuthLayout, {
  inputClass,
  buttonClass,
  AuthMessage,
  getErrorMessage,
} from '../components/auth/AuthLayout'


// Prevent duplicate verification requests in React StrictMode.
const verificationRequests = new Map()

function verifyOnce(token) {
  if (!verificationRequests.has(token)) {
    const request = verifyEmail(token).finally(() => {
      verificationRequests.delete(token)
    })

    verificationRequests.set(token, request)
  }

  return verificationRequests.get(token)
}


export default function SignupPage() {

  const { signup } = useAuth()

  const navigate = useNavigate()

  const [params] = useSearchParams()

  const token = params.get('token')

  const [form, setForm] = useState({
    name: '',
    email: '',
    password: '',
    confirmPassword: '',
  })

  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [busy, setBusy] = useState(false)

  const [mailSent, setMailSent] = useState(false)
  const [verified, setVerified] = useState(false)
  const [verifying, setVerifying] = useState(Boolean(token))
  const [showPassword, setShowPassword] = useState(false)
  const [showResend, setShowResend] = useState(false)


  useEffect(() => {

    if (!token) return

    let active = true

    setVerifying(true)
    setError('')

    verifyOnce(token)
      .then(result => {

        if (!active) return

        setVerified(true)
        setSuccess(result.message)

        navigate('/signup', {
          replace: true,
        })

      })
      .catch(error => {

        if (!active) return

        setError(getErrorMessage(error))
        setShowResend(true)

      })
      .finally(() => {

        if (active) {
          setVerifying(false)
        }

      })

    return () => {
      active = false
    }

  }, [token, navigate])


  function update(event) {

    setForm(previous => ({
      ...previous,
      [event.target.name]: event.target.value,
    }))

  }


  async function handleSubmit(event) {

    event.preventDefault()

    if (busy) return

    setError('')
    setSuccess('')

    if (form.password !== form.confirmPassword) {

      setError('Passwords do not match.')

      return
    }

    setBusy(true)

    try {

      const email = form.email.trim().toLowerCase()

      const result = await signup(
        form.name.trim(),
        email,
        form.password
      )

      setSuccess(result.message)
      setMailSent(true)

      setForm(previous => ({
        ...previous,
        email,
        password: '',
        confirmPassword: '',
      }))

    } catch (error) {

      if (error.response?.status === 409) {

        setError(
          'This email is already registered. Please sign in.'
        )

        setShowResend(true)

      } else if (error.response?.status === 503) {

        setError(getErrorMessage(error))
        setShowResend(true)

      } else {

        setError(getErrorMessage(error))

      }

    } finally {

      setBusy(false)

    }

  }


  async function handleResend(event) {

    event.preventDefault()

    if (busy) return

    if (!form.email.trim()) {

      setError('Please enter your registered email address.')

      return
    }

    setBusy(true)
    setError('')
    setSuccess('')

    try {

      const result = await resendVerification(
        form.email.trim().toLowerCase()
      )

      setSuccess(result.message)

    } catch (error) {

      setError(getErrorMessage(error))

    } finally {

      setBusy(false)

    }

  }


  return (

    <AuthLayout

      title={
        verified
          ? 'Email verified'
          : verifying
            ? 'Verifying your email'
            : mailSent
              ? 'Check your inbox'
              : 'Create your account'
      }

      subtitle={
        verified
          ? 'Your CodebaseMind account is ready.'
          : 'Start exploring repositories with AI.'
      }

    >

      <AuthMessage
        error={error}
        success={success}
      />


      {verifying ? (

        <div className="py-10 text-center">

          <div className="mx-auto mb-5 h-12 w-12 animate-spin rounded-full border-4 border-indigo-500/20 border-t-indigo-400" />

          <p className="text-sm text-slate-400">
            Verifying your email address...
          </p>

        </div>

      ) : verified ? (

        <div className="space-y-6 text-center">

          <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-emerald-500/10">

            <CheckCircle
              size={44}
              className="text-emerald-400"
            />

          </div>

          <h3 className="text-xl font-semibold">
            Account activated!
          </h3>

          <p className="text-sm text-slate-400">
            Your email has been verified successfully.
            You can now access your AI workspace.
          </p>

          <button
            type="button"
            onClick={() => navigate('/login', {
              replace: true,
            })}
            className={buttonClass}
          >
            Continue to login
          </button>

        </div>

      ) : mailSent ? (

        <div className="space-y-5 text-center">

          <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-indigo-500/10">

            <Mail
              size={42}
              className="text-indigo-400"
            />

          </div>

          <p className="text-sm text-slate-400">
            A verification email has been sent to
          </p>

          <p className="break-all font-medium text-indigo-300">
            {form.email}
          </p>

          <p className="text-sm text-slate-400">
            Open your inbox and click the verification link
            to activate your account.
          </p>

          <button
            type="button"
            onClick={handleResend}
            disabled={busy}
            className="text-sm text-indigo-400 hover:text-indigo-300 disabled:opacity-50"
          >
            {busy
              ? 'Sending...'
              : "Didn't receive the email? Resend"}
          </button>

          <Link
            to="/login"
            className="block text-sm text-slate-400"
          >
            Back to login
          </Link>

        </div>

      ) : (

        <>

          <form
            onSubmit={handleSubmit}
            className="space-y-4"
          >

            <input
              name="name"
              aria-label="Full name"
              autoComplete="name"
              placeholder="Full name"
              className={inputClass}
              value={form.name}
              onChange={update}
              minLength={2}
              maxLength={100}
              required
            />

            <input
              name="email"
              aria-label="Email address"
              autoComplete="email"
              type="email"
              placeholder="Email address"
              className={inputClass}
              value={form.email}
              onChange={update}
              required
            />

            <div className="relative">

              <input
                name="password"
                aria-label="Password"
                autoComplete="new-password"
                type={showPassword ? 'text' : 'password'}
                placeholder="Password (minimum 8 characters)"
                className={`${inputClass} pr-12`}
                value={form.password}
                onChange={update}
                minLength={8}
                maxLength={128}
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
                className="absolute right-4 top-4 text-slate-400"
              >
                {showPassword
                  ? <EyeOff size={18} />
                  : <Eye size={18} />}
              </button>

            </div>

            <input
              name="confirmPassword"
              aria-label="Confirm password"
              autoComplete="new-password"
              type={showPassword ? 'text' : 'password'}
              placeholder="Confirm password"
              className={inputClass}
              value={form.confirmPassword}
              onChange={update}
              required
            />

            <button
              type="submit"
              disabled={busy}
              className={buttonClass}
            >
              {busy
                ? 'Creating account...'
                : 'Create account'}
            </button>

          </form>


          {showResend && (

            <button
              type="button"
              onClick={handleResend}
              disabled={busy}
              className="mt-4 w-full text-center text-sm text-indigo-400 disabled:opacity-50"
            >
              Request a new verification link
            </button>

          )}


          <div className="my-5 flex items-center gap-3">

            <div className="h-px flex-1 bg-slate-700" />

            <span className="text-xs text-slate-500">
              OR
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

            Sign up with GitHub

          </button>


          <p className="mt-6 text-center text-sm text-slate-400">

            Already registered?{' '}

            <Link
              to="/login"
              className="font-medium text-indigo-400"
            >
              Sign in
            </Link>

          </p>

        </>

      )}

    </AuthLayout>

  )

}
