import { Menu } from 'lucide-react'
import { useAuth } from '../../context/AuthContext'

export default function TopBar({ onMenu }) {
  const { user } = useAuth()
  return (
    <header className="topbar">
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
        <button className="btn btn-ghost" style={{ padding: '0.5rem' }} onClick={onMenu} aria-label="Menu">
          <Menu size={18} />
        </button>
        <div>
          <div style={{ fontWeight: 700 }}>
            Hello, {user?.first_name || user?.username}
          </div>
          <div style={{ fontSize: '0.8rem', color: 'var(--ink-soft)' }}>
            School operations, unified.
          </div>
        </div>
      </div>
      <span className="role-pill">{user?.role}</span>
    </header>
  )
}
