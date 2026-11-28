import { Fragment, useEffect, useState } from 'react'
import api, { unwrap } from '../../api/client'
import EmptyState from '../../components/ui/EmptyState'

const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']

export default function TimetablePage() {
  const [slots, setSlots] = useState([])

  useEffect(() => {
    api.get('/timetable/').then((r) => setSlots(unwrap(r.data))).catch(() => setSlots([]))
  }, [])

  const times = [...new Set(slots.map((s) => String(s.start_time).slice(0, 5)))].sort()

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Timetable</h1>
          <p>Weekly schedule for your class.</p>
        </div>
      </div>

      <div className="glass panel">
        {!slots.length ? <EmptyState title="No timetable slots" /> : (
          <div className="timetable-grid">
            <div className="tt-cell head" />
            {DAYS.map((d) => <div key={d} className="tt-cell head">{d}</div>)}
            {times.map((t) => (
              <Fragment key={t}>
                <div className="tt-cell head">{t}</div>
                {DAYS.map((_, dayIdx) => {
                  const slot = slots.find(
                    (s) => s.day_of_week === dayIdx && String(s.start_time).slice(0, 5) === t
                  )
                  return (
                    <div key={`${dayIdx}-${t}`} className={`tt-cell ${slot ? 'tt-slot' : ''}`}>
                      {slot ? (
                        <>
                          <strong>{slot.subject_name}</strong>
                          <div style={{ color: 'var(--ink-soft)' }}>{slot.room || slot.teacher_name}</div>
                        </>
                      ) : null}
                    </div>
                  )
                })}
              </Fragment>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
