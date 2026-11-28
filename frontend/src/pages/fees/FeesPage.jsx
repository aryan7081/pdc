import { useEffect, useState } from 'react'
import api, { unwrap } from '../../api/client'
import { useAuth } from '../../context/AuthContext'
import Badge from '../../components/ui/Badge'
import Modal from '../../components/ui/Modal'
import StatTile from '../../components/ui/StatTile'
import EmptyState from '../../components/ui/EmptyState'

export default function FeesPage() {
  const { user } = useAuth()
  const [invoices, setInvoices] = useState([])
  const [summary, setSummary] = useState(null)
  const [payInv, setPayInv] = useState(null)
  const [amount, setAmount] = useState('')
  const [method, setMethod] = useState('UPI')

  const load = async () => {
    const [inv, sum] = await Promise.all([
      api.get('/fees/invoices/'),
      api.get('/fees/summary/'),
    ])
    setInvoices(unwrap(inv.data))
    setSummary(sum.data)
  }

  useEffect(() => { load().catch(() => {}) }, [])

  const pay = async (e) => {
    e.preventDefault()
    await api.post(`/fees/invoices/${payInv.id}/pay/`, {
      amount: amount || payInv.remaining,
      method,
    })
    setPayInv(null)
    setAmount('')
    load()
  }

  const canPay = ['STUDENT', 'PARENT', 'ADMIN'].includes(user?.role)

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>FeeGuard</h1>
          <p>Transparent invoices, overdue scoring, and instant payment recording.</p>
        </div>
      </div>

      <div className="grid-stats">
        <StatTile label="Billed" value={`₹${Math.round(summary?.total_billed || 0).toLocaleString()}`} />
        <StatTile label="Collected" value={`₹${Math.round(summary?.total_collected || 0).toLocaleString()}`} />
        <StatTile label="Outstanding" value={`₹${Math.round(summary?.outstanding || 0).toLocaleString()}`} />
        <StatTile label="Overdue" value={summary?.overdue_count ?? 0} />
      </div>

      <div className="glass panel">
        <div className="panel-title">Invoices</div>
        {!invoices.length ? <EmptyState title="No invoices" /> : (
          <div className="table-wrap">
            <table className="data">
              <thead>
                <tr>
                  <th>Title</th>
                  <th>Student</th>
                  <th>Amount</th>
                  <th>Remaining</th>
                  <th>Due</th>
                  <th>Status</th>
                  <th>Risk</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {invoices.map((inv) => (
                  <tr key={inv.id}>
                    <td>{inv.title}</td>
                    <td>{inv.student_name}</td>
                    <td>₹{Number(inv.amount).toLocaleString()}</td>
                    <td>₹{Number(inv.remaining).toLocaleString()}</td>
                    <td>{inv.due_date}</td>
                    <td><Badge status={inv.status}>{inv.status}</Badge></td>
                    <td>{inv.overdue_score || 0}</td>
                    <td>
                      {canPay && inv.status !== 'PAID' ? (
                        <button className="btn btn-primary" style={{ padding: '0.4rem 0.85rem' }} onClick={() => { setPayInv(inv); setAmount(String(inv.remaining)) }}>
                          Pay
                        </button>
                      ) : null}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <Modal open={!!payInv} onClose={() => setPayInv(null)} title="Record payment" subtitle={payInv?.title}>
        <form className="form-stack" onSubmit={pay}>
          <div>
            <label className="label">Amount</label>
            <input className="input" type="number" min="1" step="0.01" value={amount} onChange={(e) => setAmount(e.target.value)} required />
          </div>
          <div>
            <label className="label">Method</label>
            <select className="select" value={method} onChange={(e) => setMethod(e.target.value)}>
              <option>UPI</option>
              <option>CARD</option>
              <option>ONLINE</option>
              <option>CASH</option>
            </select>
          </div>
          <div className="form-actions">
            <button type="button" className="btn btn-ghost" onClick={() => setPayInv(null)}>Cancel</button>
            <button type="submit" className="btn btn-primary">Confirm payment</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
