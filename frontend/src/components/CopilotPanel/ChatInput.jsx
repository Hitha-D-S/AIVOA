/**
 * CopilotPanel/ChatInput.jsx — The input bar at the bottom of the copilot panel.
 *
 * Features:
 * - Text field with placeholder "Type a message or paste a complaint..."
 * - Paperclip icon button to trigger file upload (hidden <input type="file">)
 * - Send button (or Enter key to send)
 * - Accepts: .pdf, .docx, .txt, .eml files up to 10MB
 * - Shows filename preview when a file is attached
 * - Disabled while the copilot is processing
 */
import React, { useRef, useState } from 'react'

const MAX_FILE_SIZE = 10 * 1024 * 1024 // 10MB

export default function ChatInput({ onSendMessage, onSendFile, isProcessing, placeholder }) {
  const [text, setText] = useState('')
  const [attachedFile, setAttachedFile] = useState(null)
  const fileInputRef = useRef(null)

  const handleSend = () => {
    if (isProcessing) return
    if (attachedFile) {
      onSendFile(attachedFile)
      setAttachedFile(null)
      setText('')
    } else if (text.trim()) {
      onSendMessage(text.trim())
      setText('')
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const handleFileChange = (e) => {
    const file = e.target.files?.[0]
    if (!file) return

    if (file.size > MAX_FILE_SIZE) {
      alert('File too large. Maximum size is 10MB.')
      return
    }
    const allowed = ['.pdf', '.docx', '.txt', '.eml']
    const ext = '.' + file.name.split('.').pop().toLowerCase()
    if (!allowed.includes(ext)) {
      alert(`Unsupported file type. Allowed: ${allowed.join(', ')}`)
      return
    }
    setAttachedFile(file)
    e.target.value = '' // Reset file input so same file can be re-selected
  }

  const removeAttachment = () => setAttachedFile(null)

  return (
    <div>
      {/* Attached file preview */}
      {attachedFile && (
        <div style={{
          display: 'flex', alignItems: 'center', gap: '8px',
          padding: '8px 14px',
          background: 'rgba(79,142,247,0.08)',
          borderRadius: 'var(--radius-md)',
          marginBottom: '8px',
          fontSize: '0.8rem',
          border: '1px solid rgba(79,142,247,0.2)',
        }}>
          <span>📎</span>
          <span style={{ color: 'var(--text-primary)', fontWeight: 500, flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
            {attachedFile.name}
          </span>
          <span style={{ color: 'var(--text-muted)', fontSize: '0.72rem' }}>
            {(attachedFile.size / 1024).toFixed(0)} KB
          </span>
          <button
            onClick={removeAttachment}
            style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)', padding: '0 2px', fontSize: '0.9rem' }}
            aria-label="Remove attachment"
          >✕</button>
        </div>
      )}

      {/* Input row */}
      <div style={{
        display: 'flex',
        alignItems: 'flex-end',
        gap: '8px',
        background: 'rgba(255,255,255,0.04)',
        border: '1px solid var(--border-default)',
        borderRadius: 'var(--radius-lg)',
        padding: '8px 10px 8px 14px',
        transition: 'border-color 0.15s',
      }}
      onFocus={(e) => e.currentTarget.style.borderColor = 'var(--border-focus)'}
      onBlur={(e) => e.currentTarget.style.borderColor = 'var(--border-default)'}
      >
        {/* File attachment button */}
        <button
          id="btn-attach-file"
          className="btn-icon"
          onClick={() => fileInputRef.current?.click()}
          disabled={isProcessing}
          title="Attach file (PDF, DOCX, TXT, EML — max 10MB)"
          aria-label="Attach file"
          style={{ flexShrink: 0, marginBottom: '2px' }}
        >
          📎
        </button>
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx,.txt,.eml"
          onChange={handleFileChange}
          style={{ display: 'none' }}
          id="file-upload-input"
        />

        {/* Text input */}
        <textarea
          id="copilot-text-input"
          value={text}
          onChange={e => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={placeholder || (attachedFile ? 'Press send to process the attached file...' : 'Type a message or paste a complaint...')}
          disabled={isProcessing}
          rows={1}
          style={{
            flex: 1,
            background: 'transparent',
            border: 'none',
            outline: 'none',
            resize: 'none',
            maxHeight: '120px',
            overflowY: 'auto',
            padding: '4px 0',
            fontSize: '0.875rem',
            color: 'var(--text-primary)',
            lineHeight: 1.5,
            boxShadow: 'none',
          }}
          onInput={(e) => {
            e.target.style.height = 'auto'
            e.target.style.height = Math.min(e.target.scrollHeight, 120) + 'px'
          }}
        />

        {/* Send button */}
        <button
          id="btn-send-message"
          className="btn-icon"
          onClick={handleSend}
          disabled={isProcessing || (!text.trim() && !attachedFile)}
          title="Send (Enter)"
          aria-label="Send message"
          style={{
            flexShrink: 0,
            background: (text.trim() || attachedFile) && !isProcessing
              ? 'linear-gradient(135deg, var(--blue-primary), var(--blue-dark))'
              : 'transparent',
            color: (text.trim() || attachedFile) && !isProcessing ? '#fff' : 'var(--text-muted)',
            transition: 'all 0.15s',
            width: 34, height: 34,
            fontSize: '0.9rem',
            marginBottom: '2px',
          }}
        >
          {isProcessing ? '⏳' : '↑'}
        </button>
      </div>

      {/* Disclaimer */}
      <p style={{
        fontSize: '0.68rem', color: 'var(--text-disabled)',
        textAlign: 'center', marginTop: '6px', lineHeight: 1.4,
      }}>
        AI responses may contain errors. Please verify information.
      </p>
    </div>
  )
}
