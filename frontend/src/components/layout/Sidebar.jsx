import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard, Users, GraduationCap, CalendarDays, Wallet,
  Megaphone, MessageSquare, Sparkles, ClipboardCheck, BookOpen,
  BarChart3, Clock3
} from 'lucide-react'
import { useAuth } from '../../context/AuthContext'

const NAV = {
  ADMIN: [
    { to: '/app/admin', label: 'Dashboard', icon: LayoutDashboard, end: true },
    { to: '/app/students', label: 'Students', icon: Users },
    { to: '/app/classes', label: 'Classes', icon: GraduationCap },
    { to: '/app/attendance', label: 'Attendance', icon: ClipboardCheck },
    { to: '/app/fees', label: 'Fees', icon: Wallet },
    { to: '/app/announcements', label: 'Announcements', icon: Megaphone },
    { to: '/app/insights', label: 'InsightAI', icon: Sparkles },
    { to: '/app/messages', label: 'Messages', icon: MessageSquare },
  ],
  TEACHER: [
    { to: '/app/teacher', label: 'Dashboard', icon: LayoutDashboard, end: true },
    { to: '/app/classes', label: 'My Classes', icon: GraduationCap },
    { to: '/app/attendance', label: 'Pulse Attendance', icon: ClipboardCheck },
    { to: '/app/assignments', label: 'Assignments', icon: BookOpen },
    { to: '/app/grades', label: 'Grades', icon: BarChart3 },
    { to: '/app/announcements', label: 'Announcements', icon: Megaphone },
    { to: '/app/messages', label: 'Messages', icon: MessageSquare },
    { to: '/app/insights', label: 'InsightAI', icon: Sparkles },
  ],
  STUDENT: [
    { to: '/app/student', label: 'Dashboard', icon: LayoutDashboard, end: true },
    { to: '/app/timetable', label: 'Timetable', icon: Clock3 },
    { to: '/app/attendance', label: 'Attendance', icon: ClipboardCheck },
    { to: '/app/assignments', label: 'Assignments', icon: BookOpen },
    { to: '/app/grades', label: 'Grades', icon: BarChart3 },
    { to: '/app/fees', label: 'Fees', icon: Wallet },
    { to: '/app/announcements', label: 'Announcements', icon: Megaphone },
  ],
  PARENT: [
    { to: '/app/parent', label: 'Dashboard', icon: LayoutDashboard, end: true },
    { to: '/app/attendance', label: 'Attendance', icon: ClipboardCheck },
    { to: '/app/fees', label: 'FeeGuard', icon: Wallet },
    { to: '/app/messages', label: 'Messages', icon: MessageSquare },
    { to: '/app/announcements', label: 'Announcements', icon: Megaphone },
    { to: '/app/insights', label: 'InsightAI', icon: Sparkles },
  ],
}

export default function Sidebar({ open, onClose }) {
  const { user, logout } = useAuth()
  const items = NAV[user?.role] || []

  return (
    <aside className={`sidebar ${open ? 'open' : ''}`}>
      <NavLink to="/" className="brand" onClick={onClose}>
        <span className="brand-mark">◈</span> EduNexus
      </NavLink>
      <nav className="nav-group">
        {items.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
            onClick={onClose}
          >
            <Icon size={18} />
            {label}
          </NavLink>
        ))}
      </nav>
      <div className="sidebar-footer">
        <div style={{ fontWeight: 700, marginBottom: 4 }}>
          {user?.full_name || user?.username}
        </div>
        <div style={{ fontSize: '0.8rem', color: 'var(--ink-soft)', marginBottom: 10 }}>
          {user?.role}
        </div>
        <button className="btn btn-ghost" style={{ width: '100%' }} onClick={logout}>
          Sign out
        </button>
      </div>
    </aside>
  )
}
