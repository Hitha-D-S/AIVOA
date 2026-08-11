/**
 * CopilotPanel/CopilotPanel.jsx — Right panel: AI Complaint Intake Assistant.
 *
 * Features per assignment reference UI:
 * - Header: "AI Complaint Intake Assistant" + BETA badge
 * - Drag-and-drop upload zone (visible before first submission)
 * - OR separator + text paste section
 * - Extraction progress bar animation during processing
 * - Chat thread for conversation history
 * - Correction loop via session_id
 */
import React, { useEffect, useRef, useCallback, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import {
  addUserMessage,
  addAssistantMessage,
  addFileCard,
  setSessionId,
  setProcessing,
  setError,
} from '../../store/slices/copilotSlice.js'
import {
  applyAIExtraction,
  setFormStatus,
} from '../../store/slices/complaintSlice.js'
import { sendCopilotMessage, uploadComplaintFile } from '../../api/aivoaApi.js'
import ChatMessage from './ChatMessage.jsx'
import ChatInput from './ChatInput.jsx'
import { useToast } from '../shared/Toast.jsx'

const TYPING_MSG_ID = '__typing__'
const ALLOWED_EXTS = ['.pdf', '.docx', '.txt', '.eml']
const MAX_FILE_SIZE = 10 * 1024 * 1024

/* ─── Extraction Progress Bar ─── */
function ExtractionProgressBar({ isProcessing }) {
  const [progress, setProgress] = useState(0)
  const intervalRef = useRef(null)

  useEffect(() => {
    if (isProcessing) {
      setProgress(8)
      intervalRef.current = setInterval(() => {
        setProgress(prev => {
          // Slowly creep up to 88%, then wait for completion
          if (prev >= 88) return prev
          const step = prev < 40 ? 4 : prev < 70 ? 2 : 0.5
          return Math.min(prev + step, 88)
        })
      }, 400)
    } else {
      // Jump to 100% on completion, then hide
      if (progress > 0) {
        setProgress(100)
        setTimeout(() => setProgress(0), 600)
      }
      clearInterval(intervalRef.current)
    }
    return () => clearInterval(intervalRef.current)
  }, [isProcessing])

  if (progress === 0) return null

  return (
    <div style={{ padding: '0 20px 10px', flexShrink: 0 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
        <span style={{ fontSize: '0.68rem', fontWeight: 700, color: 'var(--blue-light)', textTransform: 'uppercase', letterSpacing: '0.08em' }}>
          Extraction Progress
        </span>
        <span style={{ fontSize: '0.68rem', color: 'var(--text-muted)', fontWeight: 600 }}>
          {Math.round(progress)}%
        </span>
      </div>
      <div style={{
        width: '100%', height: 6, background: 'rgba(255,255,255,0.06)',
        borderRadius: 'var(--radius-full)', overflow: 'hidden',
      }}>
        <div style={{
          height: '100%', width: `${progress}%`,
          background: 'linear-gradient(90deg, var(--blue-primary), var(--purple-ai))',
          borderRadius: 'var(--radius-full)',
          transition: 'width 0.4s ease',
          boxShadow: '0 0 8px rgba(79,142,247,0.5)',
        }} />
      </div>
      <p style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '5px', lineHeight: 1.4 }}>
        Analyzing document content and extracting key details…
      </p>
    </div>
  )
}

/* ─── Demo Quick-Load Buttons (for screen recording only) ─── */
const DEMO_FILES = [
  { id: 'demo-load-txt', label: 'Load Demo TXT', filename: 'complaint_sample.txt', mime: 'text/plain' },
  { id: 'demo-load-pdf', label: 'Load Demo PDF', filename: 'complaint_sample.pdf', mime: 'application/pdf' },
  { id: 'demo-load-docx', label: 'Load Demo DOCX', filename: 'complaint_sample.docx', mime: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' },
]

function DemoQuickLoad({ onFile, isProcessing }) {
  const [loading, setLoading] = React.useState(null)

  const handleLoad = async (demoFile) => {
    if (isProcessing || loading) return
    setLoading(demoFile.id)
    try {
      const res = await fetch(`http://localhost:8000/demo-files/${demoFile.filename}`)
      if (!res.ok) throw new Error(`Failed to fetch ${demoFile.filename}`)
      const blob = await res.blob()
      const file = new File([blob], demoFile.filename, { type: demoFile.mime })
      onFile(file)
    } catch (err) {
      alert(`Demo load failed: ${err.message}`)
    } finally {
      setLoading(null)
    }
  }

  return (
    <div style={{
      marginTop: '10px',
      padding: '10px 12px',
      background: 'rgba(16,185,129,0.06)',
      border: '1px solid rgba(16,185,129,0.2)',
      borderRadius: 'var(--radius-md)',
    }}>
      <div style={{ fontSize: '0.65rem', color: 'rgba(16,185,129,0.8)', fontWeight: 700, letterSpacing: '0.08em', textTransform: 'uppercase', marginBottom: '8px' }}>
        Demo Quick-Load
      </div>
      <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
        {DEMO_FILES.map(df => (
          <button
            key={df.id}
            id={df.id}
            onClick={() => handleLoad(df)}
            disabled={isProcessing || loading !== null}
            style={{
              flex: 1,
              minWidth: 90,
              background: loading === df.id ? 'rgba(16,185,129,0.2)' : 'rgba(16,185,129,0.08)',
              border: '1px solid rgba(16,185,129,0.3)',
              borderRadius: 'var(--radius-sm)',
              padding: '7px 10px',
              color: loading === df.id ? 'rgba(16,185,129,1)' : 'rgba(16,185,129,0.85)',
              fontSize: '0.72rem',
              fontWeight: 600,
              cursor: isProcessing || loading ? 'not-allowed' : 'pointer',
              fontFamily: 'var(--font-family)',
              transition: 'all 0.15s',
              opacity: isProcessing ? 0.5 : 1,
            }}
          >
            {loading === df.id ? '⏳ Loading…' : df.label}
          </button>
        ))}
      </div>
    </div>
  )
}

function UploadDropZone({ onFile, onShowPaste, isProcessing }) {
  const [isDragging, setIsDragging] = useState(false)
  const fileInputRef = useRef(null)

  const validateAndSend = (file) => {
    if (!file) return
    if (file.size > MAX_FILE_SIZE) { alert('File too large. Maximum size is 10MB.'); return }
    const ext = '.' + file.name.split('.').pop().toLowerCase()
    if (!ALLOWED_EXTS.includes(ext)) { alert(`Unsupported file type. Allowed: ${ALLOWED_EXTS.join(', ')}`); return }
    onFile(file)
  }

  const handleDrop = (e) => {
    e.preventDefault(); setIsDragging(false)
    validateAndSend(e.dataTransfer.files?.[0])
  }

  return (
    <div style={{ padding: '16px 20px', flexShrink: 0 }}>
      {/* Drag & Drop zone */}
      <div
        onDragOver={(e) => { e.preventDefault(); setIsDragging(true) }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        onClick={() => !isProcessing && fileInputRef.current?.click()}
        style={{
          border: `2px dashed ${isDragging ? 'var(--blue-primary)' : 'rgba(255,255,255,0.15)'}`,
          borderRadius: 'var(--radius-lg)',
          padding: '24px 20px',
          textAlign: 'center',
          cursor: isProcessing ? 'not-allowed' : 'pointer',
          background: isDragging ? 'rgba(79,142,247,0.06)' : 'rgba(255,255,255,0.02)',
          transition: 'all 0.2s ease',
        }}
      >
        <div style={{ fontSize: '2rem', marginBottom: '8px' }}>☁️</div>
        <p style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', margin: 0, fontWeight: 500 }}>
          Drag &amp; drop complaint document here
        </p>
        <p style={{ fontSize: '0.78rem', margin: '4px 0 0', color: 'var(--blue-primary)', fontWeight: 600 }}>
          or click to browse
        </p>
        <input
          ref={fileInputRef}
          type="file"
          accept={ALLOWED_EXTS.join(',')}
          onChange={(e) => validateAndSend(e.target.files?.[0])}
          style={{ display: 'none' }}
          id="drop-zone-file-input"
        />
      </div>

      {/* OR separator */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px', margin: '14px 0' }}>
        <div style={{ flex: 1, height: 1, background: 'var(--border-default)' }} />
        <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', fontWeight: 600, letterSpacing: '0.08em' }}>OR</span>
        <div style={{ flex: 1, height: 1, background: 'var(--border-default)' }} />
      </div>

      {/* Paste text button */}
      <button
        id="btn-paste-text"
        onClick={onShowPaste}
        disabled={isProcessing}
        style={{
          width: '100%',
          background: 'rgba(255,255,255,0.04)',
          border: '1px solid var(--border-default)',
          borderRadius: 'var(--radius-md)',
          padding: '11px 16px',
          color: 'var(--text-secondary)',
          fontSize: '0.82rem',
          fontWeight: 600,
          cursor: 'pointer',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '8px',
          transition: 'all 0.15s',
          fontFamily: 'var(--font-family)',
        }}
        onMouseEnter={e => { e.currentTarget.style.background = 'rgba(255,255,255,0.07)'; e.currentTarget.style.color = 'var(--text-primary)' }}
        onMouseLeave={e => { e.currentTarget.style.background = 'rgba(255,255,255,0.04)'; e.currentTarget.style.color = 'var(--text-secondary)' }}
      >
        📋 Paste Complaint Text / Email
      </button>

      {/* Supported formats note */}
      <div style={{
        marginTop: '10px',
        padding: '8px 12px',
        background: 'rgba(79,142,247,0.06)',
        border: '1px solid rgba(79,142,247,0.15)',
        borderRadius: 'var(--radius-md)',
        fontSize: '0.7rem',
        color: 'var(--text-muted)',
        display: 'flex',
        alignItems: 'center',
        gap: '6px',
      }}>
        <span style={{ color: 'var(--green-success)' }}>✓</span>
        Supported formats: <strong style={{ color: 'var(--text-secondary)' }}>PDF, DOCX, TXT, EML</strong>
        &nbsp;·&nbsp; Max file size: <strong style={{ color: 'var(--text-secondary)' }}>10MB</strong>
      </div>
    </div>
  )
}

export default function CopilotPanel() {
  const dispatch = useDispatch()
  const { showToast } = useToast()
  const { messages, sessionId, isProcessing } = useSelector(s => s.copilot)
  const chatEndRef = useRef(null)
  const messagesRef = useRef(messages)
  messagesRef.current = messages

  // Show upload zone when there are no real messages yet
  const hasMessages = messages.filter(m => m.type !== 'typing').length > 0
  // showPaste: user clicked "Paste text" button, expand directly to chat input
  const [showPaste, setShowPaste] = useState(false)

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const processResponse = useCallback((data) => {
    if (data.session_id) dispatch(setSessionId(data.session_id))
    dispatch(applyAIExtraction({
      form_data: data.form_data,
      diff_fields: data.diff_fields,
      missing_fields: data.missing_fields,
      bonus: {
        root_cause_suggestions: data.root_cause_suggestions,
        capa_recommendations: data.capa_recommendations,
        complaint_summary: data.complaint_summary,
        ai_risk_tier: data.ai_risk_tier,
        duplicate_warning: data.duplicate_warning,
      },
    }))
    dispatch(addAssistantMessage({ content: data.reply }))
    dispatch(setFormStatus('ready'))
  }, [dispatch])

  const handleSendMessage = useCallback(async (text) => {
    if (isProcessing) return
    setShowPaste(false)
    dispatch(addUserMessage({ content: text, type: 'text' }))
    dispatch(setProcessing(true))
    dispatch(setFormStatus('processing'))
    dispatch({ type: 'copilot/addTypingMessage', payload: { id: TYPING_MSG_ID, role: 'assistant', type: 'typing', timestamp: new Date().toISOString() } })
    try {
      const data = await sendCopilotMessage(text, sessionId)
      processResponse(data)
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'An error occurred.'
      dispatch(addAssistantMessage({ content: `⚠️ I encountered an error: ${msg}\n\nYou can fill the form manually or try again.` }))
      dispatch(setError(msg))
      dispatch(setFormStatus('idle'))
      showToast({ type: 'error', title: 'Processing Error', message: msg })
    } finally {
      dispatch({ type: 'copilot/removeTypingMessage' })
      dispatch(setProcessing(false))
    }
  }, [dispatch, isProcessing, sessionId, processResponse, showToast])

  const handleSendFile = useCallback(async (file) => {
    if (isProcessing) return
    setShowPaste(false)
    dispatch(addFileCard({ filename: file.name, fileType: file.type, fileSize: file.size }))
    dispatch(setProcessing(true))
    dispatch(setFormStatus('processing'))
    dispatch({ type: 'copilot/addTypingMessage', payload: { id: TYPING_MSG_ID, role: 'assistant', type: 'typing', timestamp: new Date().toISOString() } })
    try {
      const data = await uploadComplaintFile(file, sessionId)
      processResponse(data)
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'File processing failed.'
      dispatch(addAssistantMessage({ content: `⚠️ File processing error: ${msg}\n\nPlease try a different file or paste the complaint text directly.` }))
      dispatch(setError(msg))
      dispatch(setFormStatus('idle'))
      showToast({ type: 'error', title: 'File Processing Error', message: msg })
    } finally {
      dispatch({ type: 'copilot/removeTypingMessage' })
      dispatch(setProcessing(false))
    }
  }, [dispatch, isProcessing, sessionId, processResponse, showToast])

  const displayMessages = [
    ...messages.filter(m => m.id !== TYPING_MSG_ID),
    ...(isProcessing ? [{ id: TYPING_MSG_ID, role: 'assistant', type: 'typing', timestamp: new Date().toISOString() }] : []),
  ]

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      {/* ── Panel header ── */}
      <div style={{
        padding: '16px 20px 14px',
        borderBottom: '1px solid var(--border-default)',
        flexShrink: 0,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <div style={{
            width: 38, height: 38, borderRadius: '10px',
            background: 'linear-gradient(135deg, var(--blue-primary), var(--purple-ai))',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: '1.1rem',
            boxShadow: '0 4px 16px rgba(79,142,247,0.35)',
          }}>⚗️</div>
          <div style={{ flex: 1 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <h2 style={{ margin: 0, fontSize: '0.95rem', fontWeight: 800, letterSpacing: '-0.01em' }}>
                AI Complaint Intake Assistant
              </h2>
              <span style={{
                fontSize: '0.58rem', fontWeight: 700, letterSpacing: '0.1em',
                textTransform: 'uppercase', padding: '2px 7px',
                background: 'rgba(139,92,246,0.2)', color: 'var(--purple-ai)',
                border: '1px solid rgba(139,92,246,0.35)', borderRadius: 'var(--radius-full)',
              }}>BETA</span>
            </div>
            <p style={{ margin: 0, fontSize: '0.72rem', color: 'var(--text-muted)' }}>
              Drop complaint files or paste text below.
            </p>
          </div>
          {/* Live dot indicator */}
          <div style={{
            width: 8, height: 8, borderRadius: '50%',
            background: isProcessing ? 'var(--amber)' : 'var(--green-success)',
            boxShadow: isProcessing ? '0 0 6px var(--amber)' : '0 0 6px var(--green-success)',
            animation: isProcessing ? 'pulse-amber 1.2s ease-in-out infinite' : 'none',
          }} />
        </div>
      </div>

      {/* ── Extraction progress bar ── */}
      <ExtractionProgressBar isProcessing={isProcessing} />

      {/* ── Upload drop zone (shown when no messages yet) ── */}
      {!hasMessages && !showPaste && (
        <UploadDropZone
          onFile={handleSendFile}
          onShowPaste={() => setShowPaste(true)}
          isProcessing={isProcessing}
        />
      )}

      {/* ── Welcome message when upload zone is shown ── */}
      {!hasMessages && !showPaste && (
        <div style={{ padding: '0 20px 12px' }}>
          <div style={{
            display: 'flex', gap: '10px', alignItems: 'flex-start',
            background: 'rgba(79,142,247,0.06)',
            border: '1px solid rgba(79,142,247,0.15)',
            borderRadius: 'var(--radius-md)', padding: '12px 14px',
            marginBottom: '10px',
          }}>
            <span style={{ fontSize: '1rem', flexShrink: 0 }}>⚗️</span>
            <p style={{ margin: 0, fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.55 }}>
              Upload a complaint document or paste text above.<br />
              I will automatically extract the details and populate the form for you.
            </p>
          </div>
          <DemoQuickLoad onFile={handleSendFile} isProcessing={isProcessing} />
        </div>
      )}

      {/* ── Chat thread (shown once messages exist or paste mode active) ── */}
      {(hasMessages || showPaste) && (
        <div style={{ flex: 1, overflowY: 'auto', padding: '16px 20px 0' }}>
          {displayMessages.map(msg => (
            <ChatMessage key={msg.id} message={msg} />
          ))}
          <div ref={chatEndRef} style={{ height: 1 }} />
        </div>
      )}

      {/* Spacer when only upload zone shown */}
      {!hasMessages && !showPaste && <div style={{ flex: 1 }} />}

      {/* ── Input area ── */}
      <div style={{ padding: '10px 20px 14px', flexShrink: 0 }}>
        <DemoQuickLoad onFile={handleSendFile} isProcessing={isProcessing} />
        <div style={{
          textAlign: 'center', fontSize: '0.58rem', color: 'var(--text-disabled)',
          letterSpacing: '0.1em', textTransform: 'uppercase', fontWeight: 600, margin: '8px 0',
        }}>
          ◈ POWERED BY LANGGRAPH
        </div>
        <ChatInput
          onSendMessage={handleSendMessage}
          onSendFile={handleSendFile}
          isProcessing={isProcessing}
          placeholder={showPaste && !hasMessages ? 'Paste complaint email or text here…' : 'Ask me anything about this complaint...'}
        />
      </div>
    </div>
  )
}
