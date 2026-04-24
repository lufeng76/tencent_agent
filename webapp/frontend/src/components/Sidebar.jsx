import React, { useState } from 'react'
import SchemaTree from './SchemaTree'

export default function Sidebar({ conversations, activeId, onSelect, onCreate, onRename }) {
  const [editingId, setEditingId] = useState(null)
  const [editValue, setEditValue] = useState('')

  const startRename = (e, conv) => {
    e.stopPropagation()
    setEditingId(conv.id)
    setEditValue(conv.title)
  }

  const submitRename = (convId) => {
    if (editValue.trim()) {
      onRename(convId, editValue.trim())
    }
    setEditingId(null)
  }

  const handleKeyDown = (e, convId) => {
    if (e.key === 'Enter') submitRename(convId)
    if (e.key === 'Escape') setEditingId(null)
  }

  const formatTime = (isoStr) => {
    if (!isoStr) return ''
    const d = new Date(isoStr)
    const now = new Date()
    if (d.toDateString() === now.toDateString()) {
      return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
    return d.toLocaleDateString([], { month: 'short', day: 'numeric' })
  }

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <h2>DL2 Analytics</h2>
        <button className="new-chat-btn" onClick={onCreate}>+ New Chat</button>
      </div>
      <div className="conv-list">
        {conversations.map(conv => (
          <div
            key={conv.id}
            className={`conv-item ${conv.id === activeId ? 'active' : ''}`}
            onClick={() => onSelect(conv.id)}
          >
            {editingId === conv.id ? (
              <input
                className="conv-title-input"
                value={editValue}
                onChange={e => setEditValue(e.target.value)}
                onBlur={() => submitRename(conv.id)}
                onKeyDown={e => handleKeyDown(e, conv.id)}
                autoFocus
                onClick={e => e.stopPropagation()}
              />
            ) : (
              <>
                <span className="conv-title">{conv.title}</span>
                <button className="conv-rename-btn" onClick={e => startRename(e, conv)}>
                  ✏
                </button>
                <span className="conv-time">
                  {formatTime(conv.last_used_time || conv.create_time)}
                </span>
              </>
            )}
          </div>
        ))}
        {conversations.length === 0 && (
          <p style={{ color: 'var(--muted)', padding: '1rem', fontSize: '0.85rem' }}>
            No conversations yet
          </p>
        )}
      </div>
      <SchemaTree />
    </aside>
  )
}
