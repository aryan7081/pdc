import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../../api/client'
import StatTile from '../../components/ui/StatTile'
import Badge from '../../components/ui/Badge'

export default function StudentDashboard() {
  const [stats, setStats] = useState(null)

  useEffect(() => {
    api.get('/insights/dashboard/').then((r) => setStats(r.data)).catch(() => setStats({}))
  }, [])

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Your academic pulse</h1>
          <p>Attendance, grades, and fees — in one calm view.</p>
        </div>
        <Link to="/app/timetable" className="btn btn-ghost">Open timetable</Link>
      </div>

      <div className="grid-stats">
        <StatTile label="Attendance" value={`${stats?.attendance_rate ?? '—'}%`} />
        <StatTile label="Avg grade" value={`${stats?.avg_grade ?? '—'}%`} />
        <StatTile label="Risk score" value={stats?.risk_score ?? 0} hint={stats?.risk_level} />
        <StatTile label="Open fees" value={stats?.open_fees ?? 0} />
      </div>

      <div className="glass panel">
        <div className="panel-title">Insight snapshot</div>
        <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginBottom: '1rem' }}>
          <Badge status={stats?.risk_level || 'LOW'}>{stats?.risk_level || 'LOW'} risk</Badge>
          {stats?.fee_overdue ? <Badge status="OVERDUE">Fee attention</Badge> : <Badge tone="ok">Fees OK</Badge>}
        </div>
        <ul style={{ margin: 0, paddingLeft: '1.1rem', color: 'var(--ink-soft)', lineHeight: 1.7 }}>
          {(stats?.reasons || ['Loading signals…']).map((r) => <li key={r}>{r}</li>)}
        </ul>
      </div>
    </div>
  )
}
