const map = {
  PRESENT: 'ok',
  PAID: 'ok',
  LOW: 'ok',
  LATE: 'warn',
  PARTIAL: 'warn',
  PENDING: 'warn',
  MEDIUM: 'warn',
  ABSENT: 'danger',
  OVERDUE: 'danger',
  HIGH: 'danger',
  EXCUSED: 'muted',
  SUBMITTED: 'info',
  GRADED: 'ok',
}

export default function Badge({ children, tone, status }) {
  const t = tone || map[status] || 'muted'
  return <span className={`badge badge-${t}`}>{children || status}</span>
}
