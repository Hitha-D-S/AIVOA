/**
 * ComplaintList/ComplaintList.jsx — Complaint history list page.
 *
 * Shows all committed complaints in a sortable table with:
 *   - Complaint ID (CC-YYYY-NNNNN)
 *   - Customer name
 *   - Product + batch
 *   - Complaint category
 *   - Severity badge
 *   - Status badge
 *   - Date filed
 *
 * Fetches data from GET /api/complaints on mount.
 * Refresh button to re-fetch without page reload.
 */
import React, { useState, useEffect } from 'react'
import { listComplaints } from '../../api/aivoaApi.js'

const SEVERITY_BADGE_CLASS = {
  Critical: 'badge badge-critical',
  Major:    'badge badge-major',
  Minor:    'badge badge-minor',
}

const STATUS_STYLE = {
  'Pending Triage':      { color: 'var(--text-secondary)', bg: 'rgba(100,116,139,0.12)' },
  'Under Investigation': { color: 'var(--amber)',           bg: 'rgba(245,158,11,0.12)' },
  'CAPA Initiated':      { color: 'var(--blue-primary)',    bg: 'rgba(79,142,247,0.12)' },
  'Closed':              { color: 'var(--green-success)',   bg: 'rgba(16,185,129,0.12)' },
}

function formatDate(isoStr) {
  if (!isoStr) return '—'
  try {
    return new Date(isoStr).toLocaleDateString('en-GB', {
      day: '2-digit', month: 'short', year: 'numeric'
    })
  } catch { return isoStr }
}

export default function ComplaintList({ onNavigateToForm }) {
  const [complaints, setComplaints] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const fetchComplaints = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await listComplaints(0, 100)
      setComplaints(data)
    } catch (e) {
      setError(e.response?.data?.detail || e.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchComplaints() }, [])

  return (
    <div style={{
      minHeight: '100vh',
      padding: '32px 40px',
      maxWidth: 1300,
      margin: '0 auto',
    }}>
      {/* Page header */}
      <div style={{
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        marginBottom: '28px',
      }}>
        <div>
          <h1 style={{ fontSize: '1.4rem', fontWeight: 800, margin: 0 }}>
            🗂️ QMS Complaint Ledger
          </h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', margin: '4px 0 0' }}>
            All committed complaint records — API & FDF Quality Assurance Module
          </p>
        </div>
        <div style={{ display: 'flex', gap: '10px' }}>
          <button
            id="btn-refresh-complaints"
            className="btn btn-ghost"
            onClick={fetchComplaints}
            style={{ fontSize: '0.82rem' }}
          >
            ↺ Refresh
          </button>
          <button
            id="btn-new-complaint"
            className="btn btn-primary"
            onClick={onNavigateToForm}
          >
            + New Complaint
          </button>
        </div>
      </div>

      {/* Stats bar */}
      <div style={{ display: 'flex', gap: '12px', marginBottom: '24px', flexWrap: 'wrap' }}>
        {[
          { label: 'Total', value: complaints.length, color: 'var(--blue-primary)' },
          { label: 'Critical', value: complaints.filter(c => c.severity_suggested === 'Critical').length, color: 'var(--severity-critical)' },
          { label: 'Major', value: complaints.filter(c => c.severity_suggested === 'Major').length, color: 'var(--severity-major)' },
          { label: 'Pending Triage', value: complaints.filter(c => c.status === 'Pending Triage').length, color: 'var(--text-secondary)' },
        ].map(stat => (
          <div key={stat.label} style={{
            background: 'var(--bg-card)',
            border: '1px solid var(--border-default)',
            borderRadius: 'var(--radius-lg)',
            padding: '14px 20px',
            minWidth: '110px',
          }}>
            <div style={{ fontSize: '1.6rem', fontWeight: 800, color: stat.color }}>{stat.value}</div>
            <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>{stat.label}</div>
          </div>
        ))}
      </div>

      {/* Table */}
      <div style={{
        background: 'var(--bg-card)',
        border: '1px solid var(--border-default)',
        borderRadius: 'var(--radius-xl)',
        overflow: 'hidden',
      }}>
        {loading ? (
          <div style={{ padding: '40px', textAlign: 'center', color: 'var(--text-muted)' }}>
            Loading complaint records...
          </div>
        ) : error ? (
          <div style={{ padding: '40px', textAlign: 'center', color: 'var(--red-error)' }}>
            ⚠️ Error loading complaints: {error}
          </div>
        ) : complaints.length === 0 ? (
          <div style={{ padding: '60px', textAlign: 'center' }}>
            <div style={{ fontSize: '2.5rem', marginBottom: '12px' }}>📋</div>
            <div style={{ color: 'var(--text-secondary)', fontWeight: 500 }}>No complaints recorded yet.</div>
            <div style={{ color: 'var(--text-muted)', fontSize: '0.82rem', marginTop: '6px' }}>
              Run <code style={{ background: 'rgba(255,255,255,0.06)', padding: '2px 6px', borderRadius: '4px' }}>python seed.py</code> to add sample data,
              or use the copilot to submit a new complaint.
            </div>
          </div>
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead>
                <tr style={{ borderBottom: '1px solid var(--border-default)' }}>
                  {['Complaint ID', 'Customer', 'Product / Batch', 'Category', 'Severity', 'Status', 'Filed'].map(h => (
                    <th key={h} style={{
                      padding: '12px 16px', textAlign: 'left',
                      fontSize: '0.7rem', fontWeight: 700, color: 'var(--text-muted)',
                      textTransform: 'uppercase', letterSpacing: '0.06em',
                      background: 'rgba(255,255,255,0.02)',
                    }}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {complaints.map((c, i) => {
                  const statusStyle = STATUS_STYLE[c.status] || STATUS_STYLE['Pending Triage']
                  return (
                    <tr
                      key={c.id}
                      style={{
                        borderBottom: i < complaints.length - 1 ? '1px solid var(--border-subtle)' : 'none',
                        transition: 'background 0.15s',
                      }}
                      onMouseEnter={e => e.currentTarget.style.background = 'rgba(255,255,255,0.03)'}
                      onMouseLeave={e => e.currentTarget.style.background = 'transparent'}
                    >
                      <td style={{ padding: '13px 16px' }}>
                        <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.82rem', color: 'var(--blue-light)', fontWeight: 600 }}>
                          {c.complaint_id}
                        </span>
                      </td>
                      <td style={{ padding: '13px 16px', fontSize: '0.84rem', color: 'var(--text-primary)', maxWidth: '160px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {c.customer_name || '—'}
                      </td>
                      <td style={{ padding: '13px 16px', fontSize: '0.82rem' }}>
                        <div style={{ color: 'var(--text-primary)', fontWeight: 500, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', maxWidth: '180px' }}>
                          {c.product_name || '—'}
                        </div>
                        <div style={{ color: 'var(--text-muted)', fontSize: '0.72rem', fontFamily: 'var(--font-mono)' }}>
                          {c.batch_lot_number || '—'}
                        </div>
                      </td>
                      <td style={{ padding: '13px 16px', fontSize: '0.8rem', color: 'var(--text-secondary)', maxWidth: '160px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {c.complaint_category || '—'}
                      </td>
                      <td style={{ padding: '13px 16px' }}>
                        {c.severity_suggested ? (
                          <span className={SEVERITY_BADGE_CLASS[c.severity_suggested] || 'badge badge-pending'}>
                            {c.severity_suggested}
                          </span>
                        ) : '—'}
                      </td>
                      <td style={{ padding: '13px 16px' }}>
                        <span style={{
                          display: 'inline-flex', alignItems: 'center',
                          background: statusStyle.bg, color: statusStyle.color,
                          padding: '4px 10px', borderRadius: 'var(--radius-full)',
                          fontSize: '0.72rem', fontWeight: 600, whiteSpace: 'nowrap',
                        }}>
                          {c.status}
                        </span>
                      </td>
                      <td style={{ padding: '13px 16px', fontSize: '0.78rem', color: 'var(--text-muted)', whiteSpace: 'nowrap' }}>
                        {formatDate(c.created_at)}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Record count footer */}
      {!loading && complaints.length > 0 && (
        <p style={{ fontSize: '0.75rem', color: 'var(--text-disabled)', textAlign: 'right', marginTop: '10px' }}>
          Showing {complaints.length} complaint{complaints.length !== 1 ? 's' : ''}
        </p>
      )}
    </div>
  )
}
