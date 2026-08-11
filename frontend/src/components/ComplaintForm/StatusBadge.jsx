/**
 * ComplaintForm/StatusBadge.jsx — Top-right status badge in the left panel.
 *
 * States:
 *   idle        → "Pending Triage" (grey)
 *   processing  → "Processing..." (amber, pulsing)
 *   ready       → "Ready to Commit" (green)
 *   committed   → "Committed" (blue)
 */
import React from 'react'

const STATUS_CONFIG = {
  idle: {
    label: 'Pending Triage',
    className: 'badge badge-pending',
    icon: '○',
  },
  processing: {
    label: 'Processing…',
    className: 'badge badge-processing',
    icon: '◌',
  },
  ready: {
    label: 'Ready to Commit',
    className: 'badge badge-ready',
    icon: '●',
  },
  committed: {
    label: 'Committed',
    className: 'badge badge-ready',
    icon: '✓',
  },
}

export default function StatusBadge({ status }) {
  const config = STATUS_CONFIG[status] || STATUS_CONFIG.idle
  return (
    <span className={config.className} id="complaint-status-badge">
      <span aria-hidden="true">{config.icon}</span>
      {config.label}
    </span>
  )
}
