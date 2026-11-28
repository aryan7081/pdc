import { useEffect, useState } from 'react'
import api, { unwrap } from '../../api/client'
import { useAuth } from '../../context/AuthContext'
import Badge from '../../components/ui/Badge'
import Modal from '../../components/ui/Modal'
import EmptyState from '../../components/ui/EmptyState'

export default function AssignmentsPage() {
  const { user } = useAuth()
  const [items, setItems] = useState([])
  const [open, setOpen] = useState(false)
  const [submitFor, setSubmitFor] = useState(null)
  const [classes, setClasses] = useState([])
  const [subjects, setSubjects] = useState([])
  const [form, setForm] = useState({ title: '', description: '', class_room: '', subject: '', due_date: '', max_score: 100 })
  const [content, setContent] = useState('')

  const canCreate = user?.role === 'TEACHER' || user?.role === 'ADMIN'

  const load = () => api.get('/assignments/').then((r) => setItems(unwrap(r.data))).catch(() => setItems([]))

  useEffect(() => {
    load()
    if (canCreate) {
      api.get('/classes/').then((r) => setClasses(unwrap(r.data)))
      api.get('/subjects/').then((r) => setSubjects(unwrap(r.data)))
    }
  }, [canCreate])

  const create = async (e) => {
    e.preventDefault()
    await api.post('/assignments/', {
      ...form,
      class_room: Number(form.class_room),
      subject: Number(form.subject),
      max_score: Number(form.max_score),
      due_date: new Date(form.due_date).toISOString(),
    })
    setOpen(false)
    load()
  }

  const submit = async (e) => {
    e.preventDefault()
    await api.post('/submissions/', {
      assignment: submitFor.id,
      content,
      status: 'SUBMITTED',
    })
    setSubmitFor(null)
    setContent('')
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Assignments</h1>
          <p>Create, submit, and track class work.</p>
        </div>
        {canCreate ? <button className="btn btn-primary" onClick={() => setOpen(true)}>New assignment</button> : null}
      </div>

      <div className="glass panel">
        {!items.length ? <EmptyState /> : (
          <table className="data">
            <thead>
              <tr><th>Title</th><th>Subject</th><th>Class</th><th>Due</th><th>Max</th><th></th></tr>
            </thead>
            <tbody>
              {items.map((a) => (
                <tr key={a.id}>
                  <td>{a.title}</td>
                  <td>{a.subject_name}</td>
                  <td>{a.class_room_name}</td>
                  <td>{new Date(a.due_date).toLocaleString()}</td>
                  <td>{a.max_score}</td>
                  <td>
                    {user?.role === 'STUDENT' ? (
                      <button className="btn btn-ghost" style={{ padding: '0.35rem 0.75rem' }} onClick={() => setSubmitFor(a)}>Submit</button>
                    ) : (
                      <Badge tone="info">{a.submission_count} submitted</Badge>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <Modal open={open} onClose={() => setOpen(false)} title="New assignment">
        <form className="form-stack" onSubmit={create}>
          <input className="input" placeholder="Title" required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
          <textarea className="textarea" placeholder="Description" rows={3} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
          <select className="select" required value={form.class_room} onChange={(e) => setForm({ ...form, class_room: e.target.value })}>
            <option value="">Class</option>
            {classes.map((c) => <option key={c.id} value={c.id}>{c.display_name || c.name}</option>)}
          </select>
          <select className="select" required value={form.subject} onChange={(e) => setForm({ ...form, subject: e.target.value })}>
            <option value="">Subject</option>
            {subjects.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
          </select>
          <input className="input" type="datetime-local" required value={form.due_date} onChange={(e) => setForm({ ...form, due_date: e.target.value })} />
          <div className="form-actions">
            <button type="button" className="btn btn-ghost" onClick={() => setOpen(false)}>Cancel</button>
            <button className="btn btn-primary" type="submit">Create</button>
          </div>
        </form>
      </Modal>

      <Modal open={!!submitFor} onClose={() => setSubmitFor(null)} title="Submit work" subtitle={submitFor?.title}>
        <form className="form-stack" onSubmit={submit}>
          <textarea className="textarea" rows={5} required value={content} onChange={(e) => setContent(e.target.value)} placeholder="Your answer / notes" />
          <div className="form-actions">
            <button type="button" className="btn btn-ghost" onClick={() => setSubmitFor(null)}>Cancel</button>
            <button className="btn btn-primary" type="submit">Submit</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
