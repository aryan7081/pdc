import { useEffect, useState } from 'react'
import api, { unwrap } from '../../api/client'
import { useAuth } from '../../context/AuthContext'
import Badge from '../../components/ui/Badge'
import Modal from '../../components/ui/Modal'
import EmptyState from '../../components/ui/EmptyState'

export default function AnnouncementsPage() {
  const { user } = useAuth()
  const [items, setItems] = useState([])
  const [open, setOpen] = useState(false)
  const [form, setForm] = useState({ title: '', body: '', audience: 'ALL', pinned: false })
  const canPost = user?.role === 'ADMIN' || user?.role === 'TEACHER'

  const load = () => api.get('/announcements/').then((r) => setItems(unwrap(r.data))).catch(() => setItems([]))
  useEffect(() => { load() }, [])

  const create = async (e) => {
    e.preventDefault()
    await api.post('/announcements/', form)
    setOpen(false)
    setForm({ title: '', body: '', audience: 'ALL', pinned: false })
    load()
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Announcements</h1>
          <p>Role-scoped school broadcasts.</p>
        </div>
        {canPost ? <button className="btn btn-primary" onClick={() => setOpen(true)}>Post</button> : null}
      </div>

      <div style={{ display: 'grid', gap: '0.85rem' }}>
        {!items.length ? (
          <div className="glass panel"><EmptyState /></div>
        ) : items.map((a) => (
          <article key={a.id} className="glass panel">
            <div style={{ display: 'flex', justifyContent: 'space-between', gap: '1rem', flexWrap: 'wrap' }}>
              <h3 style={{ fontSize: '1.15rem' }}>{a.title}</h3>
              <div style={{ display: 'flex', gap: 6 }}>
                {a.pinned ? <Badge tone="info">PINNED</Badge> : null}
                <Badge tone="muted">{a.audience}</Badge>
              </div>
            </div>
            <p style={{ marginTop: '0.65rem', lineHeight: 1.6, color: 'var(--ink-soft)' }}>{a.body}</p>
            <div style={{ marginTop: '0.85rem', fontSize: '0.8rem', color: 'var(--ink-soft)' }}>
              {a.author_name} · {new Date(a.created_at).toLocaleString()}
            </div>
          </article>
        ))}
      </div>

      <Modal open={open} onClose={() => setOpen(false)} title="New announcement">
        <form className="form-stack" onSubmit={create}>
          <input className="input" placeholder="Title" required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
          <textarea className="textarea" rows={4} required value={form.body} onChange={(e) => setForm({ ...form, body: e.target.value })} />
          <select className="select" value={form.audience} onChange={(e) => setForm({ ...form, audience: e.target.value })}>
            <option value="ALL">Everyone</option>
            <option value="TEACHERS">Teachers</option>
            <option value="STUDENTS">Students</option>
            <option value="PARENTS">Parents</option>
          </select>
          <label style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
            <input type="checkbox" checked={form.pinned} onChange={(e) => setForm({ ...form, pinned: e.target.checked })} />
            Pin to top
          </label>
          <div className="form-actions">
            <button type="button" className="btn btn-ghost" onClick={() => setOpen(false)}>Cancel</button>
            <button className="btn btn-primary" type="submit">Publish</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
