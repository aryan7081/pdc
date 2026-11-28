import { useEffect, useState } from 'react'
import api, { unwrap } from '../../api/client'
import EmptyState from '../../components/ui/EmptyState'

export default function ClassesPage() {
  const [classes, setClasses] = useState([])
  const [subjects, setSubjects] = useState([])

  useEffect(() => {
    api.get('/classes/').then((r) => setClasses(unwrap(r.data))).catch(() => setClasses([]))
    api.get('/subjects/').then((r) => setSubjects(unwrap(r.data))).catch(() => setSubjects([]))
  }, [])

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Classes & subjects</h1>
          <p>Academic structure for the current year.</p>
        </div>
      </div>

      <div className="two-col">
        <div className="glass panel">
          <div className="panel-title">Classes</div>
          {!classes.length ? <EmptyState /> : (
            <table className="data">
              <thead><tr><th>Class</th><th>Year</th><th>Teacher</th><th>Students</th></tr></thead>
              <tbody>
                {classes.map((c) => (
                  <tr key={c.id}>
                    <td>{c.display_name || `${c.name}-${c.section}`}</td>
                    <td>{c.academic_year}</td>
                    <td>{c.class_teacher_name || '—'}</td>
                    <td>{c.student_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
        <div className="glass panel">
          <div className="panel-title">Subjects</div>
          {!subjects.length ? <EmptyState /> : (
            <table className="data">
              <thead><tr><th>Name</th><th>Code</th><th>Class</th></tr></thead>
              <tbody>
                {subjects.map((s) => (
                  <tr key={s.id}>
                    <td>{s.name}</td>
                    <td>{s.code}</td>
                    <td>{s.class_room_name}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  )
}
