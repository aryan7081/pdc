import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { roleHome, useAuth } from '../context/AuthContext'

export default function Login() {
  const { login, user } = useAuth()
  const navigate = useNavigate()
  const [username, setUsername] = useState('admin')
  const [password, setPassword] = useState('admin123')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  if (user) return <Navigate to={roleHome(user.role)} replace />

  const onSubmit = async (e) => {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      const u = await login(username, password)
      navigate(roleHome(u.role))
    } catch (err) {
      setError(err.response?.data?.detail || err.response?.data?.non_field_errors?.[0] || 'Login failed')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="login-page app-root">
      <motion.form
        className="glass login-card"
        onSubmit={onSubmit}
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <Link to="/" className="brand"><span className="brand-mark">◈</span> EduNexus</Link>
        <h1>Sign in</h1>
        <p className="sub">Role-based access to your school workspace.</p>

        <div className="form-stack">
          <div>
            <label className="label">Username</label>
            <input className="input" value={username} onChange={(e) => setUsername(e.target.value)} autoComplete="username" />
          </div>
          <div>
            <label className="label">Password</label>
            <input className="input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" />
          </div>
          {error ? <div style={{ color: 'var(--danger)', fontWeight: 600 }}>{error}</div> : null}
          <button className="btn btn-primary" disabled={busy} type="submit">
            {busy ? 'Signing in…' : 'Enter EduNexus'}
          </button>
        </div>

        <div className="demo-hints">
          <strong>Demo accounts</strong><br />
          admin / admin123<br />
          teacher1 / demo1234<br />
          student1 / demo1234<br />
          parent1 / demo1234
        </div>
      </motion.form>
    </div>
  )
}
