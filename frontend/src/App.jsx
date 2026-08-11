/**
 * App.jsx — Root application component.
 *
 * Three-screen navigation using useState:
 *   'landing'  → Informative home page (shown on first load)
 *   'main'     → Complaint intake (form + copilot chat)
 *   'history'  → QMS Ledger (past complaints)
 *
 * The ToastProvider wraps everything so toasts work from any component.
 */
import React, { useState } from 'react'
import { ToastProvider } from './components/shared/Toast.jsx'
import LandingPage from './pages/LandingPage.jsx'
import MainPage from './pages/MainPage.jsx'
import HistoryPage from './pages/HistoryPage.jsx'

export default function App() {
  const [page, setPage] = useState('landing') // 'landing' | 'main' | 'history'

  return (
    <ToastProvider>
      {page === 'landing' && (
        <LandingPage onEnter={() => setPage('main')} />
      )}
      {page === 'main' && (
        <MainPage onNavigateToHistory={() => setPage('history')} />
      )}
      {page === 'history' && (
        <HistoryPage onNavigateToForm={() => setPage('main')} />
      )}
    </ToastProvider>
  )
}
