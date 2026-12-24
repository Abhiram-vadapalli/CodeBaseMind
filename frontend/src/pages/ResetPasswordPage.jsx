import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'

import { resetPassword } from '../api/authApi'

import AuthLayout, {
  inputClass,
  buttonClass,
  AuthMessage,
  getErrorMessage,
} from '../components/auth/AuthLayout'

export default function ResetPasswordPage() {
  const [params] = useSearchParams()
  const token = params.get('token')

  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [busy, setBusy] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')

    if (!token) {
      setError('Invalid password reset link.')
      return
    }

    if (password !== confirmPassword) {
      setError('Passwords do not match.')
      return
    }

    setBusy(true)

    try {
      const result = await resetPassword(token, password)
      setSuccess(result.message)
      setPassword('')
      setConfirmPassword('')
    } catch (error) {
      setError(getErrorMessage(error))
    } finally {
      setBusy(false)
    }
  }

  return (
    <AuthLayout
      title="Reset password"
      subtitle="Choose a new password for your account."
    >
      <AuthMessage
        error={error || (!token ? 'Missing reset token.' : '')}
        success={success}
      />

      {!success && (
        <form onSubmit={handleSubmit} className="space-y-4">
          <input
            type="password"
            aria-label="New password"
            autoComplete="new-password"
            placeholder="New password"
            value={password}
            onChange={e => setPassword(e.target.value)}
            className={inputClass}
            minLength={8}
            maxLength={128}
            required
          />

          <input
            type="password"
            aria-label="Confirm new password"
            autoComplete="new-password"
            placeholder="Confirm new password"
            value={confirmPassword}
            onChange={e => setConfirmPassword(e.target.value)}
            className={inputClass}
            required
          />

          <button
            disabled={busy || !token}
            className={buttonClass}
          >
            {busy ? 'Updating...' : 'Reset password'}
          </button>
        </form>
      )}

      <Link
        to="/login"
        className="mt-6 block text-center text-indigo-400"
      >
        Back to login
      </Link>
    </AuthLayout>
  )
}