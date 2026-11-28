import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Area, AreaChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import api, { unwrap } from '../../api/client'
import StatTile from '../../components/ui/StatTile'
import Badge from '../../components/ui/Badge'

export default function AdminDashboard() {
  const [stats, setStats] = useState(null)
  const [risk, setRisk] = useState([])
  const [fees, setFees] = useState(null)

  useEffect(() => {
    api.get('/insights/dashboard/').then((r) => setStats(r.data)).catch(() => setStats({}))
    api.get('/insights/at-risk/?limit=5').then((r) => setRisk(unwrap(r.data))).catch(() => setRisk([]))
    api.get('/fees/summary/').then((r) => setFees(r.data)).catch(() => setFees(null))
  }, [])

  const chart = [
    { name: 'Mon', rate: 92 },
    { name: 'Tue', rate: 88 },
    { name: 'Wed', rate: 95 },
    { name: 'Thu', rate: 90 },
    { name: 'Fri', rate: stats?.today_attendance_rate || 86 },
  ]

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Command center</h1>
          <p>School-wide pulse across people, presence, and payments.</p>
        </div>
        <Link to="/app/insights" className="btn btn-primary">Open InsightAI</Link>
      </div>

      <div className="grid-stats">
        <StatTile label="Students" value={stats?.students ?? '—'} delay={0.05} />
        <StatTile label="Teachers" value={stats?.teachers ?? '—'} delay={0.1} />
        <StatTile label="Today attendance" value={`${stats?.today_attendance_rate ?? 0}%`} delay={0.15} />
        <StatTile
          label="Fee collection"
          value={`${stats?.fee_collection_rate ?? 0}%`}
          hint={fees ? `₹${Math.round(fees.total_collected).toLocaleString()} collected` : undefined}
          delay={0.2}
        />
        <StatTile label="At-risk" value={stats?.at_risk_count ?? 0} hint="InsightAI watchlist" delay={0.25} />
        <StatTile label="Overdue invoices" value={stats?.overdue_invoices ?? fees?.overdue_count ?? 0} delay={0.3} />
      </div>

      <div className="two-col">
        <div className="glass panel">
          <div className="panel-title">Attendance trend</div>
          <div style={{ width: '100%', height: 240 }}>
            <ResponsiveContainer>
              <AreaChart data={chart}>
                <defs>
                  <linearGradient id="att" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#2DD4BF" stopOpacity={0.45} />
                    <stop offset="100%" stopColor="#2DD4BF" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} />
                <YAxis domain={[60, 100]} stroke="#94a3b8" fontSize={12} />
                <Tooltip />
                <Area type="monotone" dataKey="rate" stroke="#0D9488" fill="url(#att)" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass panel">
          <div className="panel-title">
            InsightAI watchlist
            <Link to="/app/insights" style={{ fontSize: '0.85rem', color: 'var(--accent-deep)' }}>View all</Link>
          </div>
          {risk.length === 0 ? (
            <p style={{ color: 'var(--ink-soft)' }}>No elevated risk signals.</p>
          ) : (
            <div className="table-wrap">
              <table className="data">
                <thead>
                  <tr><th>Student</th><th>Risk</th><th>Signal</th></tr>
                </thead>
                <tbody>
                  {risk.map((r) => (
                    <tr key={r.student_id}>
                      <td>{r.student_name}</td>
                      <td><Badge status={r.risk_level}>{r.risk_score}</Badge></td>
                      <td style={{ fontSize: '0.82rem', color: 'var(--ink-soft)' }}>{r.reasons?.[0]}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
