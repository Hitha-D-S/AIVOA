/**
 * shared/LoadingDots.jsx — 3-dot bouncing typing indicator.
 * Used in the copilot chat to show "AIVOA is processing...".
 */
import React from 'react'

export default function LoadingDots({ label = 'Processing' }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
      <div className="loading-dots" aria-label={label}>
        <span /><span /><span />
      </div>
      <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem', fontStyle: 'italic' }}>
        {label}...
      </span>
    </div>
  )
}
