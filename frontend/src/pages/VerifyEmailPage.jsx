import { useState } from 'react'

import {
  Link,
  useSearchParams,
  useLocation,
  useNavigate,
} from 'react-router-dom'

import { Mail, CheckCircle } from 'lucide-react'

import {
  verifyEmail,
  resendVerification,
} from '../api/authApi'

import AuthLayout, {
  inputClass,
  buttonClass,
  AuthMessage,
  getErrorMessage,
} from '../components/auth/AuthLayout'

export default function VerifyEmailPage() {
  const [params] = useSearchParams()

  const location = useLocation()
  const navigate = useNavigate()

  const token = params.get('token')

  const [email, setEmail] = useState(
    location.state?.email || ''
  )

  const [error, setError] = useState('')

  const [success, setSuccess] = useState(
    token ? '' : location.state?.message || ''
  )

  const [busy, setBusy] = useState(false)
  const [verified, setVerified] = useState(false)

  async function handleVerify() {
    if (!token || busy || verified) return

    setBusy(true)
    setError('')
    setSuccess('')

    try {
      const result = await verifyEmail(token)

      setSuccess(result.message)
      setVerified(true)

    } catch (error) {
      setError(getErrorMessage(error))
    } finally {
      setBusy(false)
    }
  }

  async function handleResend(event) {
    event.preventDefault()

    if (busy) return

    setBusy(true)
    setError('')
    setSuccess('')

    try {
      const result = await resendVerification(
        email.trim().toLowerCase()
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
          : 'Verify your email'
      }
      subtitle={
        verified
          ? 'Your CodebaseMind account is now active.'
          : 'Confirm your email to activate your account.'
      }
    >
      <div className="mb-6 flex justify-center">
        <div className="flex h-20 w-20 items-center justify-center rounded-full bg-indigo-500/10">
          {verified ? (
            <CheckCircle
              size={42}
              className="text-green-400"
            />
          ) : (
            <Mail
              size={42}
              className="text-indigo-400"
            />
          )}
        </div>
      </div>

      <AuthMessage
        error={error}
        success={success}
      />

      {verified ? (
        <button
          type="button"
          onClick={() =>
            navigate('/login', {
              replace: true,
            })
          }
          className={buttonClass}
        >
          Continue to login
        </button>

      ) : token ? (
        <div className="space-y-4">
          <p className="text-center text-sm text-slate-400">
            Click below to confirm your email address.
          </p>

          <button
            type="button"
            onClick={handleVerify}
            disabled={busy}
            className={buttonClass}
          >
            {busy
              ? 'Verifying...'
              : 'Verify email'}
          </button>

          {error && (
            <Link
              to="/verify-email"
              replace
              className="block text-center text-sm text-indigo-400"
            >
              Request a new verification link
            </Link>
          )}
        </div>

      ) : (
        <div className="space-y-5">

          <p className="text-center text-sm text-slate-400">
            Check your inbox and spam folder for the
            CodebaseMind verification email.
          </p>

          <form
            onSubmit={handleResend}
            className="space-y-4"
          >
            <input
              type="email"
              aria-label="Email address"
              placeholder="Email address"
              autoComplete="email"
              value={email}
              onChange={event =>
                setEmail(event.target.value)
              }
              className={inputClass}
              disabled={busy}
              required
            />

            <button
              type="submit"
              disabled={busy}
              className={buttonClass}
            >
              {busy
                ? 'Sending...'
                : 'Resend verification'}
            </button>
          </form>

          <p className="text-center text-xs text-slate-500">
            Didn't receive the email? Request a new
            verification link using the button above.
          </p>

        </div>
      )}

      {!verified && (
        <Link
          to="/login"
          className="mt-6 block text-center text-indigo-400"
        >
          Back to login
        </Link>
      )}
    </AuthLayout>
  )
}