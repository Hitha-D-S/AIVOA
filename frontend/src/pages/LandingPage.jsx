/**
 * pages/LandingPage.jsx — Informative landing/home page for AIVOA.
 *
 * Shown on first load. Explains what AIVOA does, its key features,
 * the regulatory context, and the AI pipeline in simple terms.
 * A single CTA button navigates to the MainPage (complaint intake).
 */
import React, { useEffect, useState } from 'react'

const features = [
  {
    icon: '🤖',
    title: 'AI-Powered Extraction',
    desc: 'Paste or upload a complaint (email, PDF, Word) and the AI auto-fills all 15 QMS fields in seconds.',
  },
  {
    icon: '⚠️',
    title: 'Severity Assessment',
    desc: 'Complaints are rated Minor / Major / Critical using FDA 21 CFR Part 211 and WHO GMP guidelines.',
  },
  {
    icon: '✏️',
    title: 'Smart Correction Loop',
    desc: 'Fix mistakes in plain English — "batch is actually BMX240602" — and only that field updates with an amber glow.',
  },
  {
    icon: '🔍',
    title: 'Root Cause + CAPA',
    desc: 'Instantly receive 3 probable root causes and 4–5 corrective action steps recommended by the AI.',
  },
  {
    icon: '📋',
    title: 'QMS Ledger',
    desc: 'Every committed complaint is stored with full batch traceability, severity badges, and audit timestamps.',
  },
  {
    icon: '🔔',
    title: 'Duplicate Detection',
    desc: 'Automatically flags if the same batch or customer has raised a complaint before.',
  },
]

const pipeline = [
  { step: '01', label: 'Intake',      color: '#4F8EF7', desc: 'Receives & normalises input' },
  { step: '02', label: 'Extraction',  color: '#7BB0FF', desc: 'Fills 15 form fields via LLaMA 8B' },
  { step: '03', label: 'Facility',    color: '#8B5CF6', desc: 'Identifies manufacturing site' },
  { step: '04', label: 'Risk',        color: '#F59E0B', desc: 'Severity + next action via LLaMA 70B' },
  { step: '05', label: 'Bonus',       color: '#10B981', desc: 'Root cause, CAPA, summary, risk tier' },
  { step: '06', label: 'Completeness',color: '#4F8EF7', desc: 'Lists missing fields, builds reply' },
]

export default function LandingPage({ onEnter }) {
  const [visible, setVisible] = useState(false)

  useEffect(() => {
    const t = setTimeout(() => setVisible(true), 80)
    return () => clearTimeout(t)
  }, [])

  return (
    <div style={{
      minHeight: '100vh',
      background: 'var(--bg-primary)',
      overflowY: 'auto',
      fontFamily: 'var(--font-family)',
      opacity: visible ? 1 : 0,
      transition: 'opacity 0.6s ease',
    }}>

      {/* ── Navbar ── */}
      <nav style={{
        position: 'sticky', top: 0, zIndex: 100,
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        padding: '0 32px', height: '56px',
        background: 'rgba(8,13,26,0.92)',
        borderBottom: '1px solid var(--border-default)',
        backdropFilter: 'blur(16px)',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span style={{ fontSize: '1.3rem' }}>⚗️</span>
          <span style={{ fontWeight: 800, fontSize: '1rem', letterSpacing: '-0.01em', color: 'var(--text-primary)' }}>AIVOA</span>
          <span style={{
            fontSize: '0.6rem', color: 'var(--text-muted)',
            background: 'rgba(255,255,255,0.06)',
            padding: '2px 9px', borderRadius: '999px',
            border: '1px solid var(--border-subtle)',
            textTransform: 'uppercase', letterSpacing: '0.07em', fontWeight: 600,
          }}>Pharma QMS</span>
        </div>
        <button
          id="nav-enter-btn"
          onClick={onEnter}
          className="btn btn-primary"
          style={{ fontSize: '0.8rem', padding: '8px 18px' }}
        >
          Open Complaint Intake →
        </button>
      </nav>

      {/* ── Hero Section ── */}
      <section style={{
        textAlign: 'center',
        padding: '80px 24px 60px',
        position: 'relative',
        overflow: 'hidden',
      }}>
        {/* Background glow blobs */}
        <div style={{
          position: 'absolute', top: '-60px', left: '50%', transform: 'translateX(-50%)',
          width: '600px', height: '300px',
          background: 'radial-gradient(ellipse, rgba(79,142,247,0.12) 0%, transparent 70%)',
          pointerEvents: 'none',
        }} />
        <div style={{
          position: 'absolute', top: '20px', right: '10%',
          width: '300px', height: '300px',
          background: 'radial-gradient(ellipse, rgba(139,92,246,0.08) 0%, transparent 70%)',
          pointerEvents: 'none',
        }} />

        <div style={{
          display: 'inline-flex', alignItems: 'center', gap: '8px',
          background: 'rgba(79,142,247,0.1)', border: '1px solid rgba(79,142,247,0.25)',
          borderRadius: '999px', padding: '5px 16px', marginBottom: '28px',
          fontSize: '0.75rem', color: 'var(--blue-light)', fontWeight: 600,
          letterSpacing: '0.05em', textTransform: 'uppercase',
        }}>
          <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: '#4F8EF7', display: 'inline-block', animation: 'pulse-amber 1.5s infinite' }} />
          AI-Powered · FDA 21 CFR Part 211 Compliant
        </div>

        <h1 style={{
          fontSize: 'clamp(2rem, 5vw, 3.4rem)',
          fontWeight: 800, lineHeight: 1.15,
          background: 'linear-gradient(135deg, #F1F5F9 30%, #7BB0FF 100%)',
          WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent',
          backgroundClip: 'text',
          marginBottom: '20px',
          letterSpacing: '-0.02em',
        }}>
          Intelligent Complaint Intake<br />for Pharma QMS
        </h1>

        <p style={{
          fontSize: 'clamp(0.95rem, 2vw, 1.1rem)',
          color: 'var(--text-secondary)',
          maxWidth: '600px', margin: '0 auto 40px',
          lineHeight: 1.75,
        }}>
          Upload a complaint email or PDF — AIVOA's AI agent reads it,
          fills your 15-field QMS form automatically, assesses severity,
          and recommends corrective actions. All in seconds.
        </p>

        <div style={{ display: 'flex', gap: '14px', justifyContent: 'center', flexWrap: 'wrap' }}>
          <button
            id="hero-enter-btn"
            onClick={onEnter}
            className="btn btn-primary"
            style={{ fontSize: '0.95rem', padding: '13px 32px', borderRadius: '12px' }}
          >
            🚀 Start Filing a Complaint
          </button>
          <a
            href="http://localhost:8000/docs"
            target="_blank"
            rel="noreferrer"
            className="btn btn-ghost"
            style={{ fontSize: '0.95rem', padding: '13px 28px', borderRadius: '12px' }}
          >
            📖 API Docs
          </a>
        </div>

        {/* Stat pills */}
        <div style={{
          display: 'flex', justifyContent: 'center', gap: '24px',
          marginTop: '52px', flexWrap: 'wrap',
        }}>
          {[
            { num: '15', label: 'Form Fields Auto-Filled' },
            { num: '2', label: 'AI Model Tiers' },
            { num: '<15s', label: 'Median Response Time' },
            { num: '100%', label: 'Human-in-the-Loop' },
          ].map(({ num, label }) => (
            <div key={label} style={{
              background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border-default)',
              borderRadius: '12px', padding: '16px 28px', textAlign: 'center',
            }}>
              <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--blue-light)', lineHeight: 1 }}>{num}</div>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '5px', textTransform: 'uppercase', letterSpacing: '0.05em' }}>{label}</div>
            </div>
          ))}
        </div>
      </section>

      {/* ── Features Grid ── */}
      <section style={{ padding: '40px 32px 60px', maxWidth: '1100px', margin: '0 auto' }}>
        <div style={{ textAlign: 'center', marginBottom: '40px' }}>
          <h2 style={{ fontSize: '1.6rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '10px' }}>
            Everything a QA Officer Needs
          </h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
            One tool. From raw complaint text to a fully documented QMS record.
          </p>
        </div>

        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
          gap: '16px',
        }}>
          {features.map(({ icon, title, desc }) => (
            <div key={title} className="card" style={{
              display: 'flex', gap: '16px', padding: '20px',
              transition: 'transform 0.2s, box-shadow 0.2s, border-color 0.2s',
              cursor: 'default',
            }}
              onMouseEnter={e => {
                e.currentTarget.style.transform = 'translateY(-3px)'
                e.currentTarget.style.borderColor = 'rgba(79,142,247,0.3)'
                e.currentTarget.style.boxShadow = '0 8px 32px rgba(79,142,247,0.1)'
              }}
              onMouseLeave={e => {
                e.currentTarget.style.transform = 'translateY(0)'
                e.currentTarget.style.borderColor = ''
                e.currentTarget.style.boxShadow = ''
              }}
            >
              <div style={{
                fontSize: '1.6rem', width: '44px', height: '44px',
                background: 'rgba(79,142,247,0.08)', borderRadius: '10px',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                flexShrink: 0,
              }}>
                {icon}
              </div>
              <div>
                <div style={{ fontWeight: 700, fontSize: '0.92rem', color: 'var(--text-primary)', marginBottom: '6px' }}>{title}</div>
                <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>{desc}</div>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* ── How It Works ── */}
      <section style={{
        padding: '40px 32px 60px',
        background: 'rgba(255,255,255,0.02)',
        borderTop: '1px solid var(--border-default)',
        borderBottom: '1px solid var(--border-default)',
      }}>
        <div style={{ maxWidth: '900px', margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: '40px' }}>
            <h2 style={{ fontSize: '1.6rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '10px' }}>
              The AI Pipeline — How It Works
            </h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
              Your complaint passes through 6 specialised AI nodes, each doing one job.
            </p>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            {pipeline.map(({ step, label, color, desc }, i) => (
              <div key={step} style={{
                display: 'flex', alignItems: 'center', gap: '20px',
                background: 'rgba(255,255,255,0.03)', border: '1px solid var(--border-subtle)',
                borderRadius: '12px', padding: '16px 22px',
                borderLeft: `3px solid ${color}`,
              }}>
                <div style={{
                  fontSize: '0.7rem', fontWeight: 800, color, letterSpacing: '0.08em',
                  minWidth: '28px',
                }}>
                  {step}
                </div>
                <div style={{
                  fontWeight: 700, fontSize: '0.9rem', color: 'var(--text-primary)', minWidth: '120px',
                }}>
                  {label}
                </div>
                <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>{desc}</div>
                {i < pipeline.length - 1 && (
                  <div style={{ marginLeft: 'auto', color: 'var(--text-muted)', fontSize: '0.8rem' }}>↓</div>
                )}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Regulatory Banner ── */}
      <section style={{ padding: '48px 32px', maxWidth: '860px', margin: '0 auto', textAlign: 'center' }}>
        <div style={{
          background: 'rgba(79,142,247,0.06)', border: '1px solid rgba(79,142,247,0.2)',
          borderRadius: '16px', padding: '32px 40px',
        }}>
          <div style={{ fontSize: '1.6rem', marginBottom: '14px' }}>🏛️</div>
          <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '12px' }}>
            Built for Regulatory Compliance
          </h3>
          <p style={{ fontSize: '0.88rem', color: 'var(--text-secondary)', lineHeight: 1.75, maxWidth: '600px', margin: '0 auto 20px' }}>
            Under <strong style={{ color: 'var(--blue-light)' }}>FDA 21 CFR Part 211.198</strong> and <strong style={{ color: 'var(--blue-light)' }}>WHO GMP</strong>,
            every pharmaceutical complaint must be formally documented with batch traceability, severity classification, and disposition.
            AIVOA automates the extraction step while keeping <em>you</em> in control before the record is committed.
          </p>
          <div style={{ display: 'flex', gap: '12px', justifyContent: 'center', flexWrap: 'wrap' }}>
            {['FDA 21 CFR 211.198', 'WHO GMP', 'Human-in-the-Loop', 'Immutable QMS Records'].map(tag => (
              <span key={tag} style={{
                fontSize: '0.72rem', fontWeight: 600, color: 'var(--blue-light)',
                background: 'rgba(79,142,247,0.1)', border: '1px solid rgba(79,142,247,0.2)',
                borderRadius: '999px', padding: '4px 12px', letterSpacing: '0.04em',
              }}>{tag}</span>
            ))}
          </div>
        </div>
      </section>

      {/* ── CTA Footer ── */}
      <section style={{
        textAlign: 'center',
        padding: '40px 24px 60px',
        borderTop: '1px solid var(--border-default)',
      }}>
        <h2 style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '12px' }}>
          Ready to file a complaint?
        </h2>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '28px', fontSize: '0.9rem' }}>
          Paste or upload your complaint and let AIVOA handle the rest.
        </p>
        <button
          id="footer-enter-btn"
          onClick={onEnter}
          className="btn btn-primary"
          style={{ fontSize: '1rem', padding: '14px 40px', borderRadius: '12px' }}
        >
          🚀 Go to Complaint Intake
        </button>
        <p style={{ marginTop: '20px', fontSize: '0.72rem', color: 'var(--text-muted)' }}>
          Built for the AIVOA Pharma QMS Technical Assignment · August 2026
        </p>
      </section>

    </div>
  )
}
