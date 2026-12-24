import { useState } from 'react'
import { Link } from 'react-router-dom'

import { forgotPassword } from '../api/authApi'

import AuthLayout, {
  inputClass,
  buttonClass,
  AuthMessage,
  getErrorMessage,
} from '../components/auth/AuthLayout'

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState('')
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [busy, setBusy] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setSuccess('')
    setBusy(true)

    try {
      const result = await forgotPassword(email)
      setSuccess(result.message)
    } catch (error) {
      setError(getErrorMessage(error))
    } finally {
      setBusy(false)
    }
  }

  return (
    <AuthLayout
      title="Forgot password?"
      subtitle="Enter your registered email to receive a reset link."
    >
      <AuthMessage error={error} success={success} />

      <form onSubmit={handleSubmit} className="space-y-4">
        <input
          type="email"
          aria-label="Email address"
          autoComplete="email"
          placeholder="Email address"
          value={email}
          onChange={e => setEmail(e.target.value)}
          className={inputClass}
          required
        />

        <button disabled={busy} className={buttonClass}>
          {busy ? 'Sending...' : 'Send reset link'}
        </button>
      </form>

      <Link
        to="/login"
        className="mt-6 block text-center text-indigo-400"
      >
        Back to login
      </Link>
    </AuthLayout>
  )
}