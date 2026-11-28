import { Navigate, Outlet } from 'react-router-dom'
import { roleHome, useAuth } from '../context/AuthContext'

export default function ProtectedRoute({ roles }) {
  const { user, loading } = useAuth()

  if (loading) {
    return (
      <div className="login-page">
        <div className="glass login-card" style={{ textAlign: 'center' }}>
          <div className="brand"><span className="brand-mark">◈</span> EduNexus</div>
          <p className="sub" style={{ marginTop: '1rem' }}>Syncing your workspace…</p>
        </div>
      </div>
    )
  }

  if (!user) return <Navigate to="/login" replace />
  if (roles && !roles.includes(user.role)) {
    return <Navigate to={roleHome(user.role)} replace />
  }
  return <Outlet />
}
