/**
 * CopilotPanel/ChatMessage.jsx — Renders a single chat bubble.
 *
 * Handles three message types:
 *   text     — standard chat bubble (user or assistant)
 *   file     — file card (user upload, shown as pill card)
 *   typing   — animated typing indicator (assistant only)
 *
 * Markdown-lite: Bold (**text**) is parsed since the backend uses it
 * in copilot replies (e.g., "**Product Name** updated to...").
 */
import React from 'react'
import LoadingDots from '../shared/LoadingDots.jsx'

function parseMarkdownBold(text) {
  // Convert **text** → <strong>text</strong>
  const parts = text.split(/(\*\*[^*]+\*\*)/g)
  return parts.map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return <strong key={i} style={{ fontWeight: 700, color: 'var(--text-primary)' }}>
        {part.slice(2, -2)}
      </strong>
    }
    return part
  })
}

function FileCard({ filename, fileType, fileSize }) {
  const ext = filename?.split('.').pop()?.toUpperCase() || 'FILE'
  const typeLabel = ext === 'PDF' ? 'PDF Document'
    : ext === 'DOCX' ? 'Word Document'
    : ext === 'EML' ? 'Email File'
    : ext === 'TXT' ? 'Plain Text'
    : 'Document'

  const sizeStr = fileSize
    ? fileSize < 1024 * 1024
      ? `${(fileSize / 1024).toFixed(1)} KB`
      : `${(fileSize / (1024 * 1024)).toFixed(1)} MB`
    : ''

  const extColors = { PDF: '#EF4444', DOCX: '#2563EB', EML: '#F59E0B', TXT: '#10B981' }
  const extColor = extColors[ext] || 'var(--blue-primary)'

  return (
    <div style={{
      display: 'inline-flex', alignItems: 'center', gap: '10px',
      background: 'rgba(255,255,255,0.05)',
      border: '1px solid var(--border-default)',
      borderRadius: 'var(--radius-md)',
      padding: '10px 14px',
      maxWidth: '100%',
    }}>
      {/* File type badge */}
      <div style={{
        width: 36, height: 36, borderRadius: '8px',
        background: `${extColor}18`, border: `1px solid ${extColor}33`,
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        fontSize: '0.6rem', fontWeight: 800, color: extColor,
        letterSpacing: '0.05em', flexShrink: 0,
      }}>
        {ext}
      </div>
      <div style={{ minWidth: 0 }}>
        <div style={{ fontSize: '0.82rem', fontWeight: 600, color: 'var(--text-primary)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
          {filename}
        </div>
        <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
          {typeLabel}{sizeStr ? ` · ${sizeStr}` : ''}
        </div>
      </div>
    </div>
  )
}

export default function ChatMessage({ message }) {
  const isUser = message.role === 'user'
  const isTyping = message.type === 'typing'

  if (isTyping) {
    return (
      <div style={{ display: 'flex', alignItems: 'flex-start', gap: '10px', marginBottom: '16px' }}>
        <div style={{
          width: 30, height: 30, borderRadius: '50%', flexShrink: 0,
          background: 'linear-gradient(135deg, var(--blue-primary), var(--purple-ai))',
          display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem',
        }}>⚗️</div>
        <div style={{
          background: 'var(--bg-card)', border: '1px solid var(--border-default)',
          borderRadius: '4px 14px 14px 14px', padding: '12px 16px',
          maxWidth: '80%', animation: 'fadeIn 0.2s ease',
        }}>
          <LoadingDots label="AIVOA is processing" />
        </div>
      </div>
    )
  }

  return (
    <div style={{
      display: 'flex',
      flexDirection: isUser ? 'row-reverse' : 'row',
      alignItems: 'flex-start',
      gap: '10px',
      marginBottom: '16px',
      animation: 'fadeIn 0.25s ease',
    }}>
      {/* Avatar */}
      {!isUser && (
        <div style={{
          width: 30, height: 30, borderRadius: '50%', flexShrink: 0,
          background: 'linear-gradient(135deg, var(--blue-primary), var(--purple-ai))',
          display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.85rem',
        }}>⚗️</div>
      )}

      <div style={{ maxWidth: '80%', display: 'flex', flexDirection: 'column', gap: '6px' }}>
        {/* File card (shown before text content for file messages) */}
        {message.type === 'file' && (
          <FileCard filename={message.filename} fileType={message.fileType} fileSize={message.fileSize} />
        )}

        {/* Text bubble */}
        {message.type !== 'file' && (
          <div style={{
            background: isUser
              ? 'linear-gradient(135deg, rgba(79,142,247,0.15), rgba(37,99,235,0.12))'
              : 'var(--bg-card)',
            border: `1px solid ${isUser ? 'rgba(79,142,247,0.25)' : 'var(--border-default)'}`,
            borderRadius: isUser ? '14px 4px 14px 14px' : '4px 14px 14px 14px',
            padding: '12px 15px',
            fontSize: '0.845rem',
            color: 'var(--text-secondary)',
            lineHeight: 1.65,
            whiteSpace: 'pre-wrap',
          }}>
            {message.content.split('\n').map((line, i) => (
              <React.Fragment key={i}>
                {parseMarkdownBold(line)}
                {i < message.content.split('\n').length - 1 && <br />}
              </React.Fragment>
            ))}
          </div>
        )}

        {/* Timestamp */}
        <div style={{
          fontSize: '0.65rem', color: 'var(--text-disabled)',
          textAlign: isUser ? 'right' : 'left', paddingLeft: isUser ? 0 : '4px',
        }}>
          {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </div>
      </div>
    </div>
  )
}
