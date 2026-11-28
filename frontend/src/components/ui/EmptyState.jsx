export default function EmptyState({ title = 'Nothing here yet', hint }) {
  return (
    <div className="empty">
      <strong>{title}</strong>
      {hint ? <p style={{ marginTop: '0.4rem' }}>{hint}</p> : null}
    </div>
  )
}
