import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api, { unwrap } from '../../api/client'
import StatTile from '../../components/ui/StatTile'
import Badge from '../../components/ui/Badge'

export default function TeacherDashboard() {
  const [stats, setStats] = useState(null)
  const [risk, setRisk] = useState([])

  useEffect(() => {
    api.get('/insights/dashboard/').then((r) => setStats(r.data)).catch(() => setStats({}))
    api.get('/insights/at-risk/?limit=6').then((r) => setRisk(unwrap(r.data))).catch(() => setRisk([]))
  }, [])

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Teacher workspace</h1>
          <p>Run Pulse sessions, grade work, and catch risk early.</p>
        </div>
        <Link to="/app/attendance" className="btn btn-primary">Start Pulse session</Link>
      </div>

      <div className="grid-stats">
        <StatTile label="My classes" value={stats?.my_classes ?? '—'} />
        <StatTile label="Students" value={stats?.my_students ?? '—'} />
        <StatTile label="Sessions today" value={stats?.sessions_today ?? 0} />
        <StatTile label="Pending submissions" value={stats?.pending_submissions ?? 0} />
        <StatTile label="At-risk" value={stats?.at_risk_count ?? 0} />
      </div>

      <div className="glass panel">
        <div className="panel-title">Class risk signals</div>
        <div className="table-wrap">
          <table className="data">
            <thead>
              <tr><th>Student</th><th>Attendance</th><th>Grade avg</th><th>Risk</th></tr>
            </thead>
            <tbody>
              {risk.map((r) => (
                <tr key={r.student_id}>
                  <td>{r.student_name}</td>
                  <td>{r.attendance_rate}%</td>
                  <td>{r.avg_grade}%</td>
                  <td><Badge status={r.risk_level}>{r.risk_level}</Badge></td>
                </tr>
              ))}
              {!risk.length && (
                <tr><td colSpan={4} className="empty">No risk data yet.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
