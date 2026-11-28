import { useEffect, useState } from 'react'
import api, { unwrap } from '../../api/client'
import Badge from '../../components/ui/Badge'
import EmptyState from '../../components/ui/EmptyState'

export default function InsightsPage() {
  const [rows, setRows] = useState([])

  useEffect(() => {
    api.get('/insights/at-risk/?limit=50').then((r) => setRows(unwrap(r.data))).catch(() => setRows([]))
  }, [])

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>InsightAI</h1>
          <p>
            Composite risk from attendance deficit, grade pressure, and fee overdue flags —
            so interventions happen earlier.
          </p>
        </div>
      </div>

      <div className="glass panel">
        {!rows.length ? <EmptyState title="No elevated risk" hint="Healthy signals across the roster." /> : (
          <div className="table-wrap">
            <table className="data">
              <thead>
                <tr>
                  <th>Student</th>
                  <th>Class</th>
                  <th>Attendance</th>
                  <th>Avg grade</th>
                  <th>Fees</th>
                  <th>Risk</th>
                  <th>Why</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((r) => (
                  <tr key={r.student_id}>
                    <td>
                      <div style={{ fontWeight: 700 }}>{r.student_name}</div>
                      <div style={{ fontSize: '0.75rem', color: 'var(--ink-soft)' }}>{r.admission_no}</div>
                    </td>
                    <td>{r.class_room || '—'}</td>
                    <td>{r.attendance_rate}%</td>
                    <td>{r.avg_grade}%</td>
                    <td>{r.fee_overdue ? `₹${Math.round(r.fee_overdue_amount)}` : '—'}</td>
                    <td style={{ minWidth: 140 }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6 }}>
                        <Badge status={r.risk_level}>{r.risk_level}</Badge>
                        <span style={{ fontWeight: 700 }}>{r.risk_score}</span>
                      </div>
                      <div className="risk-bar"><span style={{ width: `${Math.min(100, r.risk_score)}%` }} /></div>
                    </td>
                    <td style={{ fontSize: '0.82rem', color: 'var(--ink-soft)', maxWidth: 260 }}>
                      {(r.reasons || []).join(' · ')}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
