/**
 * pages/HistoryPage.jsx — Complaint history / QMS ledger view.
 * Wraps ComplaintList with a back button to return to the main form.
 */
import React from 'react'
import ComplaintList from '../components/ComplaintList/ComplaintList.jsx'

export default function HistoryPage({ onNavigateToForm }) {
  return (
    <div style={{ minHeight: '100vh', background: 'var(--bg-primary)' }}>
      {/* Top navbar */}
      <nav style={{
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        padding: '0 24px', height: '52px',
        background: 'rgba(8,13,26,0.9)',
        borderBottom: '1px solid var(--border-default)',
        backdropFilter: 'blur(12px)',
        position: 'sticky', top: 0, zIndex: 100,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span style={{ fontSize: '1.2rem' }}>⚗️</span>
          <span style={{ fontWeight: 800, fontSize: '0.95rem' }}>AIVOA</span>
          <span style={{
            fontSize: '0.62rem', color: 'var(--text-muted)', background: 'rgba(255,255,255,0.06)',
            padding: '2px 8px', borderRadius: '999px', border: '1px solid var(--border-subtle)',
            textTransform: 'uppercase', letterSpacing: '0.06em', fontWeight: 600,
          }}>Pharma QMS</span>
        </div>
        <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
          <button
            id="nav-btn-intake"
            className="btn btn-primary"
            onClick={onNavigateToForm}
            style={{ fontSize: '0.78rem', padding: '7px 16px' }}
          >
            ← New Complaint Intake
          </button>
        </div>
      </nav>
      <ComplaintList onNavigateToForm={onNavigateToForm} />
    </div>
  )
}
