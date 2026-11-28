import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'

const features = [
  {
    idx: '01',
    title: 'Pulse Attendance',
    body: 'QR session check-in with live presence heatmaps and chronic absentee flags — built for reliability, not paperwork.',
  },
  {
    idx: '02',
    title: 'FeeGuard',
    body: 'Invoice lifecycle, installment tracking, and overdue scoring so finance stays transparent for admins and parents.',
  },
  {
    idx: '03',
    title: 'InsightAI',
    body: 'A composite risk engine that blends attendance, grades, and fee signals to surface students who need support early.',
  },
  {
    idx: '04',
    title: 'Nexus Messaging',
    body: 'Role-scoped announcements and parent–teacher threads that keep communication inside one trusted surface.',
  },
]

export default function Landing() {
  return (
    <div className="landing app-root">
      <nav className="landing-nav">
        <div className="brand"><span className="brand-mark">◈</span> EduNexus</div>
        <Link to="/login" className="btn btn-ghost">Sign in</Link>
      </nav>

      <section className="hero">
        <div className="hero-visual" aria-hidden>
          <div className="orb orb-a" />
          <div className="orb orb-b" />
          <div className="geo-ring" />
          <div className="geo-chip" />
        </div>
        <motion.div
          className="hero-copy"
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7 }}
        >
          <div className="hero-brand"><span>EduNexus</span></div>
          <h2>The school operating system for clarity at every role.</h2>
          <p>
            One platform for attendance, fees, academics, and parent communication —
            with intelligence that helps staff act before issues escalate.
          </p>
          <div className="hero-ctas">
            <Link to="/login" className="btn btn-primary">Enter workspace</Link>
            <a href="#features" className="btn btn-ghost">See what makes it different</a>
          </div>
        </motion.div>
      </section>

      <section className="feature-band" id="features">
        <h3>Built to stand out — not another generic SMS.</h3>
        <p>
          Faculty asked for unique features, clear scope, and rock-solid role-based access.
          EduNexus answers with Pulse, FeeGuard, and InsightAI on a secure JWT foundation.
        </p>
        <div className="feature-list">
          {features.map((f, i) => (
            <motion.div
              key={f.idx}
              className="feature-row"
              initial={{ opacity: 0, x: -16 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true, amount: 0.4 }}
              transition={{ delay: i * 0.08, duration: 0.4 }}
            >
              <div className="feature-idx">{f.idx}</div>
              <div>
                <h4>{f.title}</h4>
                <p>{f.body}</p>
              </div>
            </motion.div>
          ))}
        </div>
      </section>
    </div>
  )
}
