/**
 * pages/MainPage.jsx — The two-panel complaint intake screen.
 *
 * Layout: Side-by-side panels at full viewport height.
 *   Left (55%):  ComplaintForm — form fields + AI card
 *   Right (45%): CopilotPanel — chat interface
 *
 * The sessionId from the copilot Redux slice is passed to ComplaintForm
 * so it can include it in the commit payload (for audit trail linking).
 *
 * Navigation link to the complaint history list is in the top navbar.
 */
import React from 'react'
import { useSelector } from 'react-redux'
import ComplaintForm from '../components/ComplaintForm/ComplaintForm.jsx'
import CopilotPanel from '../components/CopilotPanel/CopilotPanel.jsx'

export default function MainPage({ onNavigateToHistory }) {
  const sessionId = useSelector(s => s.copilot.sessionId)

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', overflow: 'hidden' }}>
      {/* Top navbar */}
      <nav style={{
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        padding: '0 24px', height: '52px',
        background: 'rgba(8,13,26,0.9)',
        borderBottom: '1px solid var(--border-default)',
        backdropFilter: 'blur(12px)',
        flexShrink: 0,
        zIndex: 100,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span style={{ fontSize: '1.2rem' }}>⚗️</span>
          <span style={{ fontWeight: 800, fontSize: '0.95rem', letterSpacing: '-0.01em' }}>AIVOA</span>
          <span style={{
            fontSize: '0.62rem', color: 'var(--text-muted)', background: 'rgba(255,255,255,0.06)',
            padding: '2px 8px', borderRadius: '999px', border: '1px solid var(--border-subtle)',
            textTransform: 'uppercase', letterSpacing: '0.06em', fontWeight: 600,
          }}>
            Pharma QMS
          </span>
        </div>
        <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
          <span style={{ fontSize: '0.78rem', color: 'var(--blue-primary)', fontWeight: 600 }}>
            Complaint Intake
          </span>
          <button
            id="nav-btn-history"
            className="btn btn-ghost"
            onClick={onNavigateToHistory}
            style={{ fontSize: '0.78rem', padding: '7px 14px' }}
          >
            📋 QMS Ledger
          </button>
        </div>
      </nav>

      {/* Two-panel layout */}
      <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
        {/* Left panel — Complaint Form (55%) */}
        <div style={{
          width: '55%',
          borderRight: '1px solid var(--border-default)',
          overflowY: 'hidden',
          display: 'flex',
          flexDirection: 'column',
          background: 'var(--bg-secondary)',
        }}>
          <ComplaintForm sessionId={sessionId} />
        </div>

        {/* Right panel — Copilot Chat (45%) */}
        <div style={{
          width: '45%',
          display: 'flex',
          flexDirection: 'column',
          background: 'var(--bg-primary)',
        }}>
          <CopilotPanel />
        </div>
      </div>
    </div>
  )
}
