import { useEffect, useState } from 'react'
import api, { unwrap } from '../../api/client'
import Badge from '../../components/ui/Badge'
import EmptyState from '../../components/ui/EmptyState'

export default function GradesPage() {
  const [results, setResults] = useState([])
  const [exams, setExams] = useState([])

  useEffect(() => {
    api.get('/exam-results/').then((r) => setResults(unwrap(r.data))).catch(() => setResults([]))
    api.get('/exams/').then((r) => setExams(unwrap(r.data))).catch(() => setExams([]))
  }, [])

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <h1>Grades & exams</h1>
          <p>Results that feed InsightAI academic signals.</p>
        </div>
      </div>

      <div className="two-col">
        <div className="glass panel">
          <div className="panel-title">Exam catalogue</div>
          {!exams.length ? <EmptyState /> : (
            <table className="data">
              <thead><tr><th>Exam</th><th>Subject</th><th>Date</th><th>Max</th></tr></thead>
              <tbody>
                {exams.map((e) => (
                  <tr key={e.id}>
                    <td>{e.title}</td>
                    <td>{e.subject_name}</td>
                    <td>{e.date}</td>
                    <td>{e.max_score}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
        <div className="glass panel">
          <div className="panel-title">Results</div>
          {!results.length ? <EmptyState /> : (
            <table className="data">
              <thead><tr><th>Student</th><th>Exam</th><th>Score</th><th>%</th><th>Grade</th></tr></thead>
              <tbody>
                {results.map((r) => (
                  <tr key={r.id}>
                    <td>{r.student_name}</td>
                    <td>{r.exam_title}</td>
                    <td>{r.score}/{r.max_score}</td>
                    <td>{r.percentage}%</td>
                    <td><Badge tone={r.grade_letter?.startsWith('A') ? 'ok' : r.grade_letter === 'F' ? 'danger' : 'warn'}>{r.grade_letter}</Badge></td>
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
