/**
 * Redux store — configures the global state for the AIVOA application.
 *
 * Slices:
 *   complaint — manages the left-panel form fields and AI extraction state
 *   copilot   — manages the right-panel chat messages and session state
 */
import { configureStore } from '@reduxjs/toolkit'
import complaintReducer from './slices/complaintSlice.js'
import copilotReducer from './slices/copilotSlice.js'

export const store = configureStore({
  reducer: {
    complaint: complaintReducer,
    copilot: copilotReducer,
  },
})
