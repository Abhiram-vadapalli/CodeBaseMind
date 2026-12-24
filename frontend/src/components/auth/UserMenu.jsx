import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { UserRound, LogOut } from 'lucide-react'

import useAuth from '../../hooks/useAuth'

export default function UserMenu() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const [open, setOpen] = useState(false)
  const [busy, setBusy] = useState(false)

  if (!user) return null

  async function handleLogout() {
    setBusy(true)

    try {
      await logout()
    } catch {
      window.alert(
        'Local session cleared, but server logout could not be confirmed.'
      )
    } finally {
      navigate('/login', { replace: true })
    }
  }

  return (
    <div className="relative">
      <button
        type="button"
        aria-label="Account menu"
        aria-expanded={open}
        onClick={() => setOpen(!open)}
        className="flex h-10 w-10 items-center justify-center rounded-full bg-indigo-600 text-white"
      >
        <UserRound size={19} />
      </button>

      {open && (
        <div className="absolute right-0 top-12 z-50 w-64 rounded-xl border border-slate-700 bg-slate-900 p-4 text-white shadow-xl">

          <p className="font-semibold">{user.name}</p>

          <p className="mt-1 break-all text-xs text-slate-400">
            {user.email}
          </p>

          <div className="my-4 h-px bg-slate-700" />

          <button
            onClick={handleLogout}
            disabled={busy}
            className="flex w-full items-center gap-3 rounded-lg p-2 text-sm text-red-400 hover:bg-slate-800"
          >
            <LogOut size={18} />

            {busy ? 'Signing out...' : 'Sign out'}
          </button>
        </div>
      )}
    </div>
  )
}