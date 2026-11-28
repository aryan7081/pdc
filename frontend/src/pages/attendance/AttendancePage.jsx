import { useEffect, useState } from 'react'
import { QRCodeSVG } from 'qrcode.react'
import { format } from 'date-fns'
import api, { unwrap } from '../../api/client'
import { useAuth } from '../../context/AuthContext'
import Badge from '../../components/ui/Badge'
import Modal from '../../components/ui/Modal'
import EmptyState from '../../components/ui/EmptyState'

export default function AttendancePage() {
  const { user } = useAuth()
  const [sessions, setSessions] = useState([])
  const [classes, setClasses] = useState([])
  const [selected, setSelected] = useState(null)
  const [qr, setQr] = useState(null)
  const [createOpen, setCreateOpen] = useState(false)
  const [form, setForm] = useState({ class_room: '', period: 'Period 1' })
  const [tokenInput, setTokenInput] = useState('')
  const [msg, setMsg] = useState('')
  const [heatmap, setHeatmap] = useState([])

  const canCreate = user?.role === 'TEACHER' || user?.role === 'ADMIN'
  const canScan = user?.role === 'STUDENT'

  const load = async () => {
    const [s, c, h] = await Promise.all([
      api.get('/attendance/sessions/'),
      api.get('/classes/').catch(() => ({ data: [] })),
      api.get('/attendance/heatmap/').catch(() => ({ data: { days: [] } })),
    ])
    setSessions(unwrap(s.data))
    setClasses(unwrap(c.data))
    setHeatmap(h.data.days || [])
  }

  useEffect(() => { load().catch(() => {}) }, [])

  const createSession = async (e) => {
    e.preventDefault()
    const { data } = await api.post('/attendance/sessions/', {
      class_room: Number(form.class_room),
      period: form.period,
      date: format(new Date(), 'yyyy-MM-dd'),
      is_active: true,
      expires_at: new Date(Date.now() + 2 * 60 * 60 * 1000).toISOString(),
    })
    setCreateOpen(false)
    await load()
    openQr(data.id)
  }

  const openQr = async (id) => {
    const { data } = await api.get(`/attendance/sessions/${id}/`)
    setSelected(data)
    const qrRes = await api.get(`/attendance/sessions/${id}/qr/`)
    setQr(qrRes.data)
  }

  const markQr = async (e) => {
    e.preventDefault()
    try {
      await api.post('/attendance/mark-qr/', { token: tokenInput.trim() })
      setMsg('Marked present via Pulse QR.')
      setTokenInput('')
      load()
    } catch (err) {
      setMsg(err.response?.data?.detail || 'Could not mark attendance')
    }
  }

  const markManual = async (studentId, status) => {
    if (!selected) return
    await api.post('/attendance/mark-manual/', {
      session_id: selected.id,
      records: [{ student_id: studentId, status }],
    })
    openQr(selected.id)
    load()
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Pulse Attendance</h1>
          <p>QR sessions, manual override, and presence heatmaps.</p>
        </div>
        {canCreate ? (
          <button className="btn btn-primary" onClick={() => setCreateOpen(true)}>New session</button>
        ) : null}
      </div>

      {canScan ? (
        <div className="glass panel" style={{ marginBottom: '1rem' }}>
          <div className="panel-title">Scan / enter session token</div>
          <form className="form-stack" onSubmit={markQr} style={{ maxWidth: 480 }}>
            <input className="input" placeholder="Paste session UUID or EDUNEXUS-ATTEND token" value={tokenInput} onChange={(e) => setTokenInput(e.target.value.replace(/^EDUNEXUS-ATTEND:/, ''))} />
            <button className="btn btn-primary" type="submit">Mark present</button>
            {msg ? <div style={{ color: 'var(--accent-deep)', fontWeight: 600 }}>{msg}</div> : null}
          </form>
        </div>
      ) : null}

      <div className="two-col">
        <div className="glass panel">
          <div className="panel-title">Sessions</div>
          {!sessions.length ? <EmptyState title="No sessions yet" /> : (
            <div className="table-wrap">
              <table className="data">
                <thead>
                  <tr><th>Date</th><th>Class</th><th>Period</th><th>Present</th><th></th></tr>
                </thead>
                <tbody>
                  {sessions.map((s) => (
                    <tr key={s.id}>
                      <td>{s.date}</td>
                      <td>{s.class_room_name}</td>
                      <td>{s.period || '—'}</td>
                      <td>{s.present_count}/{s.total_students}</td>
                      <td>
                        <button className="btn btn-ghost" style={{ padding: '0.4rem 0.8rem' }} onClick={() => openQr(s.id)}>
                          Open
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        <div className="glass panel">
          <div className="panel-title">Presence heatmap</div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
            {heatmap.map((d) => (
              <div
                key={d.date}
                title={`${d.date}: ${d.rate}%`}
                style={{
                  width: 28,
                  height: 28,
                  borderRadius: 6,
                  background: `rgba(13, 148, 136, ${Math.max(0.15, d.rate / 100)})`,
                  border: '1px solid var(--stroke)',
                }}
              />
            ))}
            {!heatmap.length ? <EmptyState title="No heatmap data" /> : null}
          </div>
        </div>
      </div>

      <Modal open={!!selected} onClose={() => { setSelected(null); setQr(null) }} title="Session detail" subtitle={selected ? `${selected.class_room_name} · ${selected.date}` : ''}>
        {qr ? (
          <div className="qr-box" style={{ marginBottom: '1rem' }}>
            <QRCodeSVG value={qr.qr_payload} size={180} />
            <p style={{ marginTop: '0.75rem', fontSize: '0.8rem', color: 'var(--ink-soft)', wordBreak: 'break-all' }}>
              {qr.qr_payload}
            </p>
            <Badge tone={qr.is_active ? 'ok' : 'danger'}>{qr.is_active ? 'ACTIVE' : 'EXPIRED'}</Badge>
          </div>
        ) : null}
        <div className="table-wrap">
          <table className="data">
            <thead><tr><th>Student</th><th>Status</th><th>Method</th>{canCreate ? <th></th> : null}</tr></thead>
            <tbody>
              {(selected?.records || []).map((r) => (
                <tr key={r.id}>
                  <td>{r.student_name}</td>
                  <td><Badge status={r.status}>{r.status}</Badge></td>
                  <td>{r.method}</td>
                  {canCreate ? (
                    <td>
                      <button className="btn btn-ghost" style={{ padding: '0.3rem 0.6rem' }} onClick={() => markManual(r.student, 'PRESENT')}>P</button>
                      <button className="btn btn-ghost" style={{ padding: '0.3rem 0.6rem' }} onClick={() => markManual(r.student, 'ABSENT')}>A</button>
                    </td>
                  ) : null}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Modal>

      <Modal open={createOpen} onClose={() => setCreateOpen(false)} title="New Pulse session" subtitle="Generates a live QR token for your class.">
        <form className="form-stack" onSubmit={createSession}>
          <div>
            <label className="label">Class</label>
            <select className="select" required value={form.class_room} onChange={(e) => setForm({ ...form, class_room: e.target.value })}>
              <option value="">Select class</option>
              {classes.map((c) => <option key={c.id} value={c.id}>{c.display_name || `${c.name}-${c.section}`}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Period</label>
            <input className="input" value={form.period} onChange={(e) => setForm({ ...form, period: e.target.value })} />
          </div>
          <div className="form-actions">
            <button type="button" className="btn btn-ghost" onClick={() => setCreateOpen(false)}>Cancel</button>
            <button type="submit" className="btn btn-primary">Create & show QR</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
