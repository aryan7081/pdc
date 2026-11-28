import { useEffect, useState } from 'react'
import api, { unwrap } from '../../api/client'
import EmptyState from '../../components/ui/EmptyState'

export default function StudentsPage() {
  const [students, setStudents] = useState([])
  const [search, setSearch] = useState('')

  useEffect(() => {
    const q = search ? `?search=${encodeURIComponent(search)}` : ''
    api.get(`/students/${q}`).then((r) => setStudents(unwrap(r.data))).catch(() => setStudents([]))
  }, [search])

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Students</h1>
          <p>Roster with admission IDs and class placement.</p>
        </div>
        <input
          className="input"
          style={{ maxWidth: 260 }}
          placeholder="Search name or admission no"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      <div className="glass panel">
        {!students.length ? <EmptyState title="No students found" /> : (
          <div className="table-wrap">
            <table className="data">
              <thead>
                <tr><th>Name</th><th>Username</th><th>Admission</th><th>Class</th><th>Parent</th></tr>
              </thead>
              <tbody>
                {students.map((s) => (
                  <tr key={s.id}>
                    <td>{s.full_name || `${s.first_name} ${s.last_name}`}</td>
                    <td>{s.username}</td>
                    <td>{s.student_profile?.admission_no || '—'}</td>
                    <td>{s.student_profile?.class_room_name || '—'}</td>
                    <td>{s.student_profile?.parent_name || '—'}</td>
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
