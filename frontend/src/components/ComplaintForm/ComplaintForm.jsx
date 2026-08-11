/**
 * ComplaintForm/ComplaintForm.jsx — Left panel of the two-panel layout.
 *
 * This component renders the full complaint form with four sections:
 *   1. Origin & Customer Details
 *   2. Product & Batch Identification
 *   3. Facility & Material Impact
 *   4. Defect Analysis + AI Copilot Risk Assessment card
 *
 * Key behaviors:
 * - Every field starts empty (no placeholder values)
 * - After AI extraction, fields animate from empty → populated
 * - Changed fields get the amber highlight animation (from diff_fields)
 * - User can manually edit any field after AI population
 * - "Commit to QMS Ledger" POSTs the final data to the backend
 * - "Reset Form" clears both form and copilot chat
 */
import React, { useEffect, useRef, useState } from 'react'
import { useSelector, useDispatch } from 'react-redux'
import {
  updateFormField,
  clearHighlight,
  resetForm,
  setFormStatus,
  setCommitError,
} from '../../store/slices/complaintSlice.js'
import { resetCopilot } from '../../store/slices/copilotSlice.js'
import { commitComplaint } from '../../api/aivoaApi.js'
import StatusBadge from './StatusBadge.jsx'
import AICopilotCard from './AICopilotCard.jsx'
import { useToast } from '../shared/Toast.jsx'

/* ─── Reusable labelled form field with highlight animation ─── */
function FormField({ id, label, required, highlighted, onHighlightEnd, children }) {
  const ref = useRef(null)

  useEffect(() => {
    if (highlighted && ref.current) {
      // Attach highlight class then auto-remove after animation
      const el = ref.current
      el.classList.add('field-highlighted')
      const timer = setTimeout(() => {
        el.classList.remove('field-highlighted')
        onHighlightEnd?.()
      }, 2200)
      return () => clearTimeout(timer)
    }
  }, [highlighted, onHighlightEnd])

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '5px' }}>
      <label
        htmlFor={id}
        style={{
          fontSize: '0.72rem', fontWeight: 600, textTransform: 'uppercase',
          letterSpacing: '0.07em', color: 'var(--text-muted)',
          display: 'flex', alignItems: 'center', gap: '4px',
        }}
      >
        {label}
        {required && <span style={{ color: 'var(--blue-primary)' }}>*</span>}
      </label>
      {React.cloneElement(children, { ref, id })}
    </div>
  )
}

// Select wrapper
const FormSelect = React.forwardRef(({ id, value, onChange, options, placeholder }, ref) => (
  <select id={id} ref={ref} value={value} onChange={onChange}>
    <option value="">{placeholder}</option>
    {options.map(opt => (
      <option key={opt} value={opt}>{opt}</option>
    ))}
  </select>
))

// Input wrapper
const FormInput = React.forwardRef(({ id, value, onChange, placeholder, type = 'text' }, ref) => (
  <input id={id} ref={ref} type={type} value={value} onChange={onChange} placeholder={placeholder} />
))

// Textarea wrapper
const FormTextarea = React.forwardRef(({ id, value, onChange, placeholder, rows = 4 }, ref) => (
  <textarea id={id} ref={ref} value={value} onChange={onChange} placeholder={placeholder} rows={rows} />
))

/* ─── Section header ─── */
function SectionHeader({ number, title }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '14px', marginTop: '4px' }}>
      <div style={{
        width: 22, height: 22, borderRadius: '50%',
        background: 'linear-gradient(135deg, var(--blue-primary), var(--blue-dark))',
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        fontSize: '0.65rem', fontWeight: 700, color: '#fff', flexShrink: 0,
      }}>{number}</div>
      <span style={{ fontSize: '0.78rem', fontWeight: 700, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.08em' }}>
        {title}
      </span>
      <div style={{ flex: 1, height: 1, background: 'var(--border-subtle)' }} />
    </div>
  )
}

export default function ComplaintForm({ sessionId }) {
  const dispatch = useDispatch()
  const { showToast } = useToast()
  const { formData, formStatus, highlightedFields, missingFields, bonusData, commitError } = useSelector(s => s.complaint)
  const [isCommitting, setIsCommitting] = useState(false)

  const isHighlighted = (field) => highlightedFields.includes(field)
  const handleClearHighlight = (field) => () => dispatch(clearHighlight(field))

  const handleField = (field) => (e) =>
    dispatch(updateFormField({ field, value: e.target.value }))

  const handleReset = () => {
    dispatch(resetForm())
    dispatch(resetCopilot())
    showToast({ type: 'info', title: 'Form Reset', message: 'The form and copilot session have been cleared.' })
  }

  const handleCommit = async () => {
    if (!formData.customer_name || !formData.product_name) {
      showToast({ type: 'warning', title: 'Incomplete Form', message: 'Customer Name and Product Name are required.' })
      return
    }

    setIsCommitting(true)
    dispatch(setFormStatus('processing'))

    try {
      const result = await commitComplaint({
        session_id: sessionId,
        form_data: formData,
        root_cause_suggestions: bonusData.root_cause_suggestions,
        capa_recommendations: bonusData.capa_recommendations,
        complaint_summary: bonusData.complaint_summary,
        ai_risk_tier: bonusData.ai_risk_tier,
      })
      dispatch(setFormStatus('committed'))
      showToast({
        type: 'success',
        title: 'Committed to QMS Ledger',
        message: `${result.complaint_id} has been recorded successfully.`,
        duration: 6000,
      })
    } catch (err) {
      const msg = err.response?.data?.detail || err.message
      dispatch(setFormStatus('ready'))
      dispatch(setCommitError(msg))
      showToast({ type: 'error', title: 'Commit Failed', message: msg })
    } finally {
      setIsCommitting(false)
    }
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      {/* Panel header */}
      <div style={{
        display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between',
        padding: '20px 24px 16px',
        borderBottom: '1px solid var(--border-default)',
        flexShrink: 0,
      }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '4px' }}>
            <div style={{
              width: 36, height: 36, borderRadius: '10px',
              background: 'linear-gradient(135deg, var(--blue-primary), var(--blue-dark))',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: '1rem',
            }}>🔬</div>
            <div>
              <h1 style={{ fontSize: '1.05rem', fontWeight: 800, letterSpacing: '-0.01em', margin: 0 }}>
                Log Customer Complaint
              </h1>
              <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', margin: 0 }}>
                API &amp; FDF Quality Assurance Module
              </p>
            </div>
          </div>
        </div>
        <StatusBadge status={formStatus} />
      </div>

      {/* Duplicate warning banner */}
      {bonusData.duplicate_warning && (
        <div style={{
          margin: '12px 16px 0',
          padding: '10px 14px',
          background: 'rgba(245,158,11,0.1)',
          border: '1px solid rgba(245,158,11,0.3)',
          borderRadius: 'var(--radius-md)',
          fontSize: '0.8rem', color: 'var(--amber)', lineHeight: 1.5,
        }}>
          {bonusData.duplicate_warning}
        </div>
      )}

      {/* Missing fields warning */}
      {missingFields.length > 0 && formStatus === 'ready' && (
        <div style={{
          margin: '10px 16px 0',
          padding: '10px 14px',
          background: 'rgba(79,142,247,0.08)',
          border: '1px solid rgba(79,142,247,0.2)',
          borderRadius: 'var(--radius-md)',
          fontSize: '0.78rem', color: 'var(--blue-light)', lineHeight: 1.5,
        }}>
          ℹ️ <strong>Completeness check:</strong> Please provide — {missingFields.join(', ')}
        </div>
      )}

      {/* Scrollable form body */}
      <div style={{ flex: 1, overflowY: 'auto', padding: '16px 24px', display: 'flex', flexDirection: 'column', gap: '20px' }}>

        {/* ── Section 1: Origin & Customer Details ── */}
        <div>
          <SectionHeader number="1" title="Origin & Customer Details" />
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            <FormField id="complaint_source" label="Complaint Source" highlighted={isHighlighted('complaint_source')} onHighlightEnd={handleClearHighlight('complaint_source')}>
              <FormSelect
                value={formData.complaint_source}
                onChange={handleField('complaint_source')}
                placeholder="Awaiting AI extraction..."
                options={['Pharmacy', 'Email', 'Phone', 'Distributor', 'Hospital', 'Direct Customer']}
              />
            </FormField>
            <FormField id="customer_name" label="Customer Name" required highlighted={isHighlighted('customer_name')} onHighlightEnd={handleClearHighlight('customer_name')}>
              <FormInput value={formData.customer_name} onChange={handleField('customer_name')} placeholder="Awaiting AI extraction..." />
            </FormField>
          </div>
        </div>

        {/* ── Section 2: Product & Batch Identification ── */}
        <div>
          <SectionHeader number="2" title="Product & Batch Identification" />
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
              <FormField id="product_name" label="Product Name" required highlighted={isHighlighted('product_name')} onHighlightEnd={handleClearHighlight('product_name')}>
                <FormInput value={formData.product_name} onChange={handleField('product_name')} placeholder="Awaiting AI extraction..." />
              </FormField>
              <FormField id="product_strength" label="Product Strength / Grade" highlighted={isHighlighted('product_strength')} onHighlightEnd={handleClearHighlight('product_strength')}>
                <FormInput value={formData.product_strength} onChange={handleField('product_strength')} placeholder="e.g., 500 mg, IP/BP Grade" />
              </FormField>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
              <FormField id="batch_lot_number" label="Batch / Lot Number" required highlighted={isHighlighted('batch_lot_number')} onHighlightEnd={handleClearHighlight('batch_lot_number')}>
                <FormInput value={formData.batch_lot_number} onChange={handleField('batch_lot_number')} placeholder="Awaiting AI extraction..." />
              </FormField>
              <FormField id="affected_quantity" label="Affected Quantity" highlighted={isHighlighted('affected_quantity')} onHighlightEnd={handleClearHighlight('affected_quantity')}>
                <FormInput value={formData.affected_quantity} onChange={handleField('affected_quantity')} placeholder="e.g., 12 capsules, 25 kg" />
              </FormField>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
              <FormField id="manufacturing_date" label="Manufacturing Date" highlighted={isHighlighted('manufacturing_date')} onHighlightEnd={handleClearHighlight('manufacturing_date')}>
                <FormInput type="date" value={formData.manufacturing_date} onChange={handleField('manufacturing_date')} placeholder="" />
              </FormField>
              <FormField id="expiry_date" label="Expiry Date" highlighted={isHighlighted('expiry_date')} onHighlightEnd={handleClearHighlight('expiry_date')}>
                <FormInput type="date" value={formData.expiry_date} onChange={handleField('expiry_date')} placeholder="" />
              </FormField>
            </div>
          </div>
        </div>

        {/* ── Section 3: Complaint Details ── */}
        <div>
          <SectionHeader number="3" title="Complaint Details" />
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
              <FormField id="complaint_category" label="Complaint Type" required highlighted={isHighlighted('complaint_category')} onHighlightEnd={handleClearHighlight('complaint_category')}>
                <FormSelect
                  value={formData.complaint_category}
                  onChange={handleField('complaint_category')}
                  placeholder="Awaiting AI classification..."
                  options={[
                    'Product Defect - Discoloration',
                    'Foreign Matter Contamination',
                    'Packaging Defect',
                    'Potency Deviation',
                    'Labeling Error',
                    'Microbial Contamination',
                    'Dissolution Failure',
                    'Physical Defect',
                  ]}
                />
              </FormField>
              <FormField id="complaint_date" label="Complaint Date" highlighted={isHighlighted('complaint_date')} onHighlightEnd={handleClearHighlight('complaint_date')}>
                <FormInput type="date" value={formData.complaint_date} onChange={handleField('complaint_date')} placeholder="" />
              </FormField>
            </div>

            <FormField id="complaint_description" label="Detailed Complaint Description" highlighted={isHighlighted('complaint_description')} onHighlightEnd={handleClearHighlight('complaint_description')}>
              <FormTextarea
                value={formData.complaint_description}
                onChange={handleField('complaint_description')}
                placeholder="AI will synthesize the complaint into a formal QMS description..."
                rows={4}
              />
            </FormField>
          </div>
        </div>

        {/* ── Section 4: Initial Assessment & Priority ── */}
        <div>
          <SectionHeader number="4" title="Initial Assessment & Priority" />
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '14px' }}>
            <FormField id="severity_suggested" label="Initial Severity" highlighted={isHighlighted('severity_suggested')} onHighlightEnd={handleClearHighlight('severity_suggested')}>
              <FormSelect
                value={formData.severity_suggested}
                onChange={handleField('severity_suggested')}
                placeholder="Awaiting AI assessment..."
                options={['Critical', 'Major', 'Minor']}
              />
            </FormField>
            <FormField id="priority" label="Priority" highlighted={isHighlighted('priority')} onHighlightEnd={handleClearHighlight('priority')}>
              <FormSelect
                value={formData.priority}
                onChange={handleField('priority')}
                placeholder="Awaiting AI assessment..."
                options={['Critical', 'High', 'Medium', 'Low']}
              />
            </FormField>
          </div>

          {/* AI Copilot Risk Assessment Card */}
          <AICopilotCard formData={formData} bonusData={bonusData} />
        </div>
      </div>

      {/* ── Footer: Commit + Reset ── */}
      <div style={{
        padding: '16px 24px',
        borderTop: '1px solid var(--border-default)',
        display: 'flex', flexDirection: 'column', gap: '10px',
        flexShrink: 0,
      }}>
        {commitError && (
          <div style={{ fontSize: '0.78rem', color: 'var(--red-error)', textAlign: 'center' }}>
            ⚠️ {commitError}
          </div>
        )}
        <button
          id="btn-commit"
          className="btn btn-commit"
          onClick={handleCommit}
          disabled={isCommitting || formStatus === 'idle' || formStatus === 'committed'}
          aria-label="Save Complaint"
        >
          {isCommitting ? '⏳ Saving...' : formStatus === 'committed' ? '✓ Saved' : '📋 Save Complaint'}
        </button>
        <button
          id="btn-reset"
          className="btn btn-ghost"
          onClick={handleReset}
          style={{ fontSize: '0.82rem' }}
        >
          ↺ Reset Form
        </button>
      </div>
    </div>
  )
}
