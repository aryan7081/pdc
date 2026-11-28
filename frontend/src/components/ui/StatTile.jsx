import { motion } from 'framer-motion'

export default function StatTile({ label, value, hint, delay = 0 }) {
  return (
    <motion.div
      className="glass stat-tile"
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay, duration: 0.35 }}
    >
      <div className="label-sm">{label}</div>
      <div className="value">{value}</div>
      {hint ? <div className="hint">{hint}</div> : null}
    </motion.div>
  )
}
