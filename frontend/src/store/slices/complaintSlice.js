/**
 * complaintSlice.js — Redux state for the left-panel complaint form.
 *
 * Key design decisions:
 * - formData mirrors ComplaintFormData exactly (same field names as backend)
 * - highlightedFields is a Set (as array) of field keys that should show
 *   the amber highlight animation — populated from diff_fields on each
 *   copilot response. The component clears each field's highlight after 2s.
 * - formStatus drives the status badge: 'idle' → 'processing' → 'ready' → 'committed'
 * - bonusData holds the extra AI outputs (root cause, CAPA, summary, risk tier)
 */
import { createSlice } from '@reduxjs/toolkit'

const EMPTY_FORM = {
  complaint_source: '',
  customer_name: '',
  product_name: '',
  product_strength: '',
  batch_lot_number: '',
  affected_quantity: '',
  manufacturing_date: '',
  expiry_date: '',
  originating_site_block: '',
  impacted_npm: '',
  complaint_category: '',
  complaint_date: '',
  complaint_description: '',
  priority: '',
  severity_suggested: '',
  suggested_next_action: '',
  initial_risk_assessment: '',
}

const initialState = {
  formData: { ...EMPTY_FORM },
  formStatus: 'idle',          // 'idle' | 'processing' | 'ready' | 'committed'
  highlightedFields: [],        // array of field keys to animate
  missingFields: [],            // from completeness checker
  bonusData: {
    root_cause_suggestions: [],
    capa_recommendations: [],
    complaint_summary: null,
    ai_risk_tier: null,
    duplicate_warning: null,
  },
  commitError: null,
}

const complaintSlice = createSlice({
  name: 'complaint',
  initialState,
  reducers: {
    /**
     * setFormStatus — updates the status badge label and optionally
     * triggers the 'processing' pulse animation.
     */
    setFormStatus(state, action) {
      state.formStatus = action.payload
    },

    /**
     * updateFormField — called on every manual keystroke in a form field.
     * Directly edits a single field; does NOT affect highlighted state.
     */
    updateFormField(state, action) {
      const { field, value } = action.payload
      state.formData[field] = value
      // If form has any non-empty field, it's at least partially filled
      if (state.formStatus === 'idle' && value) {
        state.formStatus = 'ready'
      }
    },

    /**
     * applyAIExtraction — called when the copilot returns a full extraction.
     * Patches the form with AI-extracted values and marks changed fields
     * for highlight animation.
     *
     * diff_fields contains only the keys changed THIS turn, enabling
     * precise per-field amber highlight animation.
     */
    applyAIExtraction(state, action) {
      const { form_data, diff_fields, missing_fields, bonus } = action.payload

      // Patch only non-null/non-empty values from the AI response
      Object.entries(form_data).forEach(([key, value]) => {
        if (value !== null && value !== undefined && value !== '') {
          state.formData[key] = value
        }
      })

      // Highlight only the fields that changed this turn
      state.highlightedFields = Object.keys(diff_fields).filter(
        k => diff_fields[k] !== null && diff_fields[k] !== undefined && diff_fields[k] !== ''
      )

      state.missingFields = missing_fields || []
      state.formStatus = 'ready'

      if (bonus) {
        state.bonusData = {
          root_cause_suggestions: bonus.root_cause_suggestions || [],
          capa_recommendations: bonus.capa_recommendations || [],
          complaint_summary: bonus.complaint_summary || null,
          ai_risk_tier: bonus.ai_risk_tier || null,
          duplicate_warning: bonus.duplicate_warning || null,
        }
      }
    },

    /**
     * clearHighlight — removes a field from the highlighted set.
     * Called by each form field component after its animation ends.
     */
    clearHighlight(state, action) {
      state.highlightedFields = state.highlightedFields.filter(
        f => f !== action.payload
      )
    },

    /**
     * resetForm — clears all form data and resets to idle state.
     */
    resetForm(state) {
      state.formData = { ...EMPTY_FORM }
      state.formStatus = 'idle'
      state.highlightedFields = []
      state.missingFields = []
      state.bonusData = initialState.bonusData
      state.commitError = null
    },

    setCommitError(state, action) {
      state.commitError = action.payload
    },
  },
})

export const {
  setFormStatus,
  updateFormField,
  applyAIExtraction,
  clearHighlight,
  resetForm,
  setCommitError,
} = complaintSlice.actions

export default complaintSlice.reducer
