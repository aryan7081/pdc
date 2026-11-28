import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../../api/client'
import StatTile from '../../components/ui/StatTile'
import Badge from '../../components/ui/Badge'

export default function ParentDashboard() {
  const [stats, setStats] = useState(null)

  useEffect(() => {
    api.get('/insights/dashboard/').then((r) => setStats(r.data)).catch(() => setStats({}))
  }, [])

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Family overview</h1>
          <p>Track linked students, fees, and school messages.</p>
        </div>
        <Link to="/app/fees" className="btn btn-primary">Open FeeGuard</Link>
      </div>

      <div className="grid-stats">
        <StatTile label="Children" value={stats?.children_count ?? 0} />
        <StatTile label="Open fees" value={stats?.open_fees ?? 0} />
        <StatTile label="Attention needed" value={stats?.at_risk_count ?? 0} />
      </div>

      <div className="glass panel">
        <div className="panel-title">Linked students</div>
        <div className="table-wrap">
          <table className="data">
            <thead>
              <tr><th>Name</th><th>Class</th><th>Attendance</th><th>Grade</th><th>Risk</th></tr>
            </thead>
            <tbody>
              {(stats?.children || []).map((c) => (
                <tr key={c.student_id}>
                  <td>{c.student_name}</td>
                  <td>{c.class_room || '—'}</td>
                  <td>{c.attendance_rate}%</td>
                  <td>{c.avg_grade}%</td>
                  <td><Badge status={c.risk_level}>{c.risk_level}</Badge></td>
                </tr>
              ))}
              {!stats?.children?.length && (
                <tr><td colSpan={5} className="empty">No linked students yet.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
