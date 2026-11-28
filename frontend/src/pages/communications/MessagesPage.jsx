import { useEffect, useState } from 'react'
import api, { unwrap } from '../../api/client'
import EmptyState from '../../components/ui/EmptyState'

export default function MessagesPage() {
  const [threads, setThreads] = useState([])
  const [active, setActive] = useState(null)
  const [messages, setMessages] = useState([])
  const [body, setBody] = useState('')

  const loadThreads = () => api.get('/threads/').then((r) => setThreads(unwrap(r.data))).catch(() => setThreads([]))

  useEffect(() => { loadThreads() }, [])

  const openThread = async (t) => {
    setActive(t)
    const { data } = await api.get(`/threads/${t.id}/messages/`)
    setMessages(unwrap(data))
  }

  const send = async (e) => {
    e.preventDefault()
    if (!active || !body.trim()) return
    await api.post(`/threads/${active.id}/messages/`, { body })
    setBody('')
    openThread(active)
    loadThreads()
  }

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Nexus Messaging</h1>
          <p>Parent–teacher threads with student context.</p>
        </div>
      </div>

      <div className="glass panel chat-layout">
        <div className="thread-list">
          {!threads.length ? <EmptyState title="No threads" /> : threads.map((t) => (
            <button
              key={t.id}
              className={`thread-item ${active?.id === t.id ? 'active' : ''}`}
              onClick={() => openThread(t)}
              style={{ textAlign: 'left', width: '100%' }}
            >
              <div style={{ fontWeight: 700 }}>{t.subject}</div>
              <div style={{ fontSize: '0.78rem', color: 'var(--ink-soft)', marginTop: 4 }}>
                {t.last_message?.body?.slice(0, 48) || 'No messages'}
              </div>
            </button>
          ))}
        </div>

        <div className="chat-panel">
          {!active ? (
            <EmptyState title="Select a conversation" hint="Threads appear for participants only." />
          ) : (
            <>
              <div className="panel-title">{active.subject}</div>
              <div className="chat-messages">
                {messages.map((m) => (
                  <div key={m.id} className={`bubble ${m.sender_name ? '' : ''}`} style={{ alignSelf: 'flex-start' }}>
                    <div style={{ fontSize: '0.72rem', fontWeight: 700, marginBottom: 4, color: 'var(--accent-deep)' }}>
                      {m.sender_name} · {m.sender_role}
                    </div>
                    {m.body}
                  </div>
                ))}
              </div>
              <form className="chat-compose" onSubmit={send}>
                <input className="input" value={body} onChange={(e) => setBody(e.target.value)} placeholder="Write a message…" />
                <button className="btn btn-primary" type="submit">Send</button>
              </form>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
