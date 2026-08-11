/**
 * ComplaintForm/AICopilotCard.jsx — The AI Copilot Risk Assessment inset card.
 *
 * Shows: Severity (Suggested), Suggested Next Action, Initial Risk Assessment.
 * Below: expandable sections for Root Cause, CAPA, Summary, Risk Tier.
 *
 * The shield icon and "AI Copilot Risk Assessment" label are from the demo spec.
 */
import React, { useState } from 'react'
import { useSelector } from 'react-redux'

const SEVERITY_COLORS = {
  Critical: 'var(--severity-critical)',
  Major:    'var(--severity-major)',
  Minor:    'var(--severity-minor)',
}

function SeverityPill({ severity }) {
  if (!severity) return (
    <span style={{ color: 'var(--text-muted)', fontStyle: 'italic', fontSize: '0.8rem' }}>
      Awaiting AI assessment...
    </span>
  )
  const color = SEVERITY_COLORS[severity] || 'var(--text-secondary)'
  return (
    <span style={{
      display: 'inline-flex', alignItems: 'center', gap: '6px',
      background: `${color}18`, color, border: `1px solid ${color}44`,
      padding: '4px 12px', borderRadius: '999px',
      fontSize: '0.8rem', fontWeight: 700, letterSpacing: '0.05em', textTransform: 'uppercase',
    }}>
      <span style={{ width: 7, height: 7, borderRadius: '50%', background: color, display: 'inline-block' }} />
      {severity}
    </span>
  )
}

export default function AICopilotCard({ formData, bonusData }) {
  const [showBonus, setShowBonus] = useState(false)

  return (
    <div style={{
      background: 'linear-gradient(135deg, rgba(79,142,247,0.08) 0%, rgba(139,92,246,0.06) 100%)',
      border: '1px solid rgba(79,142,247,0.2)',
      borderRadius: 'var(--radius-lg)',
      padding: '16px',
      marginTop: '4px',
    }}>
      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
        <div style={{
          width: 32, height: 32,
          background: 'linear-gradient(135deg, rgba(79,142,247,0.2), rgba(139,92,246,0.2))',
          borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center',
          border: '1px solid rgba(79,142,247,0.3)',
          fontSize: '1rem',
        }}>🛡️</div>
        <div>
          <div style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--blue-light)', letterSpacing: '0.04em' }}>
            AI COPILOT RISK ASSESSMENT
          </div>
          <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
            Powered by LangGraph + Groq
          </div>
        </div>
      </div>

      {/* Row: Severity */}
      <div style={{ marginBottom: '12px' }}>
        <label style={{ display: 'block', fontSize: '0.7rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: '6px' }}>
          Severity (Suggested)
        </label>
        <SeverityPill severity={formData.severity_suggested} />
      </div>

      {/* Row: Suggested Next Action */}
      <div style={{ marginBottom: '12px' }}>
        <label style={{ display: 'block', fontSize: '0.7rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: '6px' }}>
          Suggested Next Action
        </label>
        {formData.suggested_next_action ? (
          <div style={{ fontSize: '0.82rem', color: 'var(--text-primary)', fontWeight: 500, lineHeight: 1.5 }}>
            {formData.suggested_next_action}
          </div>
        ) : (
          <div style={{ fontSize: '0.82rem', color: 'var(--text-muted)', fontStyle: 'italic' }}>
            Awaiting AI classification...
          </div>
        )}
      </div>

      {/* Row: Initial Risk Assessment */}
      <div style={{ marginBottom: '12px' }}>
        <label style={{ display: 'block', fontSize: '0.7rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: '6px' }}>
          Initial Risk Assessment
        </label>
        {formData.initial_risk_assessment ? (
          <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
            {formData.initial_risk_assessment}
          </div>
        ) : (
          <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontStyle: 'italic' }}>
            Awaiting AI extraction...
          </div>
        )}
      </div>

      {/* Bonus: AI Risk Tier */}
      {bonusData.ai_risk_tier && (
        <div style={{
          display: 'flex', alignItems: 'center', gap: '8px',
          marginBottom: '12px',
          padding: '8px 12px',
          background: 'rgba(139,92,246,0.08)',
          border: '1px solid rgba(139,92,246,0.2)',
          borderRadius: 'var(--radius-md)',
        }}>
          <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>AI Risk Tier:</span>
          <SeverityPill severity={bonusData.ai_risk_tier} />
        </div>
      )}

      {/* Expand/Collapse Bonus Features */}
      {(bonusData.root_cause_suggestions?.length > 0 || bonusData.capa_recommendations?.length > 0 || bonusData.complaint_summary) && (
        <>
          <button
            onClick={() => setShowBonus(prev => !prev)}
            style={{
              background: 'none', border: 'none', cursor: 'pointer',
              color: 'var(--blue-primary)', fontSize: '0.78rem', fontWeight: 600,
              display: 'flex', alignItems: 'center', gap: '4px', padding: 0,
              marginBottom: showBonus ? '12px' : 0,
            }}
          >
            {showBonus ? '▼' : '▶'} {showBonus ? 'Hide' : 'Show'} Detailed AI Analysis
          </button>

          {showBonus && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', animation: 'fadeIn 0.2s ease' }}>
              {/* Root Cause Recommendations */}
              {bonusData.root_cause_suggestions?.length > 0 && (
                <div>
                  <label style={{ display: 'block', fontSize: '0.7rem', fontWeight: 700, color: 'var(--amber)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: '6px' }}>
                    🔍 Root Cause Suggestions
                  </label>
                  <ul style={{ margin: 0, paddingLeft: '16px' }}>
                    {bonusData.root_cause_suggestions.map((rc, i) => (
                      <li key={i} style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '3px', lineHeight: 1.4 }}>
                        {rc}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* CAPA Recommendations */}
              {bonusData.capa_recommendations?.length > 0 && (
                <div>
                  <label style={{ display: 'block', fontSize: '0.7rem', fontWeight: 700, color: 'var(--green-success)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: '6px' }}>
                    ✅ CAPA Recommendations
                  </label>
                  <ol style={{ margin: 0, paddingLeft: '16px' }}>
                    {bonusData.capa_recommendations.map((step, i) => (
                      <li key={i} style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '4px', lineHeight: 1.4 }}>
                        {step}
                      </li>
                    ))}
                  </ol>
                </div>
              )}

              {/* Complaint Summary */}
              {bonusData.complaint_summary && (
                <div>
                  <label style={{ display: 'block', fontSize: '0.7rem', fontWeight: 700, color: 'var(--purple-ai)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: '6px' }}>
                    📋 Management Summary
                  </label>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.6, background: 'rgba(139,92,246,0.06)', padding: '10px', borderRadius: 'var(--radius-md)', border: '1px solid rgba(139,92,246,0.15)' }}>
                    {bonusData.complaint_summary}
                  </div>
                </div>
              )}
            </div>
          )}
        </>
      )}
    </div>
  )
}
