/**
 * api/aivoaApi.js — Axios-based API client for AIVOA backend.
 *
 * All calls go through /api/* (proxied to FastAPI by Vite in dev).
 * In production, set VITE_API_BASE_URL env var.
 *
 * Functions are plain async functions (not RTK Query) for simplicity —
 * RTK Query's cache invalidation overhead isn't needed here since we
 * manage all state manually in the Redux slices.
 */
import axios from 'axios'

const BASE_URL = import.meta.env.VITE_API_BASE_URL || ''

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 120000, // 2 minutes — LangGraph pipelines can take 20-40s
})

/**
 * Send a text message to the copilot.
 * @param {string} message — the user's pasted complaint text or correction
 * @param {string|null} sessionId — null on first turn
 */
export async function sendCopilotMessage(message, sessionId = null) {
  const response = await api.post('/api/copilot/message', {
    message,
    session_id: sessionId,
  })
  return response.data
}

/**
 * Upload a file to the copilot.
 * @param {File} file — the uploaded file object from the file input
 * @param {string|null} sessionId — null on first turn
 */
export async function uploadComplaintFile(file, sessionId = null) {
  const formData = new FormData()
  formData.append('file', file)
  if (sessionId) {
    formData.append('session_id', sessionId)
  }
  const response = await api.post('/api/copilot/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return response.data
}

/**
 * Commit the final reviewed complaint to the QMS ledger.
 */
export async function commitComplaint(payload) {
  const response = await api.post('/api/complaints/commit', payload)
  return response.data
}

/**
 * List all committed complaints.
 */
export async function listComplaints(skip = 0, limit = 50) {
  const response = await api.get('/api/complaints', { params: { skip, limit } })
  return response.data
}

/**
 * Get a single complaint by CC-YYYY-NNNNN ID.
 */
export async function getComplaint(complaintId) {
  const response = await api.get(`/api/complaints/${complaintId}`)
  return response.data
}

/**
 * Update complaint status.
 */
export async function updateComplaintStatus(complaintId, status) {
  const response = await api.patch(
    `/api/complaints/${complaintId}/status`,
    null,
    { params: { status } }
  )
  return response.data
}

export default api
