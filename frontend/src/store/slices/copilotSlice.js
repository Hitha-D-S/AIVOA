/**
 * copilotSlice.js — Redux state for the right-panel AIVOA Copilot chat.
 *
 * messages: Array of chat message objects:
 *   { id, role: 'assistant'|'user', content, type: 'text'|'file', filename?, timestamp }
 *
 * sessionId: The UUID returned by the backend on the first turn.
 *   Sent on every subsequent call to enable the correction loop.
 *   Null = new session.
 *
 * isProcessing: Controls the typing indicator (3-dot animation) shown
 *   while the backend LangGraph pipeline is running.
 */
import { createSlice, nanoid } from '@reduxjs/toolkit'

const WELCOME_MESSAGE = {
  id: 'welcome',
  role: 'assistant',
  content: "Ready to process new complaints. You can paste the raw email from the customer, or upload a PDF of the complaint report. I will extract the data and run the initial risk assessment.",
  type: 'text',
  timestamp: new Date().toISOString(),
}

const initialState = {
  messages: [WELCOME_MESSAGE],
  sessionId: null,
  isProcessing: false,
  error: null,
}

const copilotSlice = createSlice({
  name: 'copilot',
  initialState,
  reducers: {
    addUserMessage(state, action) {
      const { content, type = 'text', filename } = action.payload
      state.messages.push({
        id: nanoid(),
        role: 'user',
        content,
        type,
        filename,
        timestamp: new Date().toISOString(),
      })
    },

    addAssistantMessage(state, action) {
      const { content } = action.payload
      state.messages.push({
        id: nanoid(),
        role: 'assistant',
        content,
        type: 'text',
        timestamp: new Date().toISOString(),
      })
    },

    addFileCard(state, action) {
      /**
       * Adds a file card message to the chat thread.
       * This represents an uploaded file — shown as a pill-shaped card
       * with icon + filename + file type + size.
       */
      const { filename, fileType, fileSize } = action.payload
      state.messages.push({
        id: nanoid(),
        role: 'user',
        content: filename,
        type: 'file',
        filename,
        fileType,
        fileSize,
        timestamp: new Date().toISOString(),
      })
    },

    setSessionId(state, action) {
      state.sessionId = action.payload
    },

    setProcessing(state, action) {
      state.isProcessing = action.payload
    },

    setError(state, action) {
      state.error = action.payload
    },

    /**
     * resetCopilot — called when the form is reset. Clears chat history
     * and session so a new complaint starts fresh.
     */
    resetCopilot(state) {
      state.messages = [WELCOME_MESSAGE]
      state.sessionId = null
      state.isProcessing = false
      state.error = null
    },

    // Typing indicator — adds/removes a typing message by ID
    addTypingMessage(state, action) {
      // Remove any existing typing message first
      state.messages = state.messages.filter(m => m.id !== '__typing__')
      state.messages.push(action.payload)
    },

    removeTypingMessage(state) {
      state.messages = state.messages.filter(m => m.id !== '__typing__')
    },
  },
})

export const {
  addUserMessage,
  addAssistantMessage,
  addFileCard,
  setSessionId,
  setProcessing,
  setError,
  resetCopilot,
} = copilotSlice.actions

export default copilotSlice.reducer
