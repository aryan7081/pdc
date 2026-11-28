import { Navigate, Route, Routes } from 'react-router-dom'
import ProtectedRoute from './components/ProtectedRoute'
import AppShell from './components/layout/AppShell'
import Landing from './pages/Landing'
import Login from './pages/Login'
import AdminDashboard from './pages/dashboards/AdminDashboard'
import TeacherDashboard from './pages/dashboards/TeacherDashboard'
import StudentDashboard from './pages/dashboards/StudentDashboard'
import ParentDashboard from './pages/dashboards/ParentDashboard'
import StudentsPage from './pages/students/StudentsPage'
import AttendancePage from './pages/attendance/AttendancePage'
import FeesPage from './pages/fees/FeesPage'
import ClassesPage from './pages/academics/ClassesPage'
import TimetablePage from './pages/academics/TimetablePage'
import AssignmentsPage from './pages/academics/AssignmentsPage'
import GradesPage from './pages/academics/GradesPage'
import AnnouncementsPage from './pages/communications/AnnouncementsPage'
import MessagesPage from './pages/communications/MessagesPage'
import InsightsPage from './pages/insights/InsightsPage'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<Login />} />

      <Route element={<ProtectedRoute />}>
        <Route path="/app" element={<AppShell />}>
          <Route element={<ProtectedRoute roles={['ADMIN']} />}>
            <Route path="admin" element={<AdminDashboard />} />
            <Route path="students" element={<StudentsPage />} />
          </Route>

          <Route element={<ProtectedRoute roles={['TEACHER']} />}>
            <Route path="teacher" element={<TeacherDashboard />} />
          </Route>

          <Route element={<ProtectedRoute roles={['STUDENT']} />}>
            <Route path="student" element={<StudentDashboard />} />
          </Route>

          <Route element={<ProtectedRoute roles={['PARENT']} />}>
            <Route path="parent" element={<ParentDashboard />} />
          </Route>

          <Route element={<ProtectedRoute roles={['ADMIN', 'TEACHER', 'STUDENT', 'PARENT']} />}>
            <Route path="attendance" element={<AttendancePage />} />
            <Route path="announcements" element={<AnnouncementsPage />} />
          </Route>

          <Route element={<ProtectedRoute roles={['ADMIN', 'TEACHER', 'STUDENT', 'PARENT']} />}>
            <Route path="fees" element={<FeesPage />} />
          </Route>

          <Route element={<ProtectedRoute roles={['ADMIN', 'TEACHER']} />}>
            <Route path="classes" element={<ClassesPage />} />
          </Route>

          <Route element={<ProtectedRoute roles={['ADMIN', 'TEACHER', 'STUDENT', 'PARENT']} />}>
            <Route path="timetable" element={<TimetablePage />} />
            <Route path="assignments" element={<AssignmentsPage />} />
            <Route path="grades" element={<GradesPage />} />
            <Route path="messages" element={<MessagesPage />} />
            <Route path="insights" element={<InsightsPage />} />
          </Route>

          <Route index element={<Navigate to="/login" replace />} />
        </Route>
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
