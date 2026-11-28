import { useState } from 'react'
import { Outlet } from 'react-router-dom'
import Sidebar from './Sidebar'
import TopBar from './TopBar'

export default function AppShell() {
  const [open, setOpen] = useState(false)
  return (
    <div className="shell app-root">
      <Sidebar open={open} onClose={() => setOpen(false)} />
      <div className="main">
        <TopBar onMenu={() => setOpen((v) => !v)} />
        <Outlet />
      </div>
      {open ? (
        <div
          className="modal-backdrop"
          style={{ zIndex: 30 }}
          onClick={() => setOpen(false)}
        />
      ) : null}
    </div>
  )
}
