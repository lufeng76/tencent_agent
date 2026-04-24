import React, { useState } from 'react'
import SchemaTree from './SchemaTree'

function groupByDate(conversations) {
  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  const yesterday = new Date(today.getTime() - 86400000)
  const weekAgo = new Date(today.getTime() - 7 * 86400000)

  const groups = { today: [], yesterday: [], week: [], older: [] }

  for (const conv of conversations) {
    const ts = conv.last_used_time || conv.create_time
    if (!ts) { groups.older.push(conv); continue }
    const d = new Date(ts)
    if (d >= today) groups.today.push(conv)
    else if (d >= yesterday) groups.yesterday.push(conv)
    else if (d >= weekAgo) groups.week.push(conv)
    else groups.older.push(conv)
  }

  const result = []
  if (groups.today.length) result.push({ label: 'Today', items: groups.today })
  if (groups.yesterday.length) result.push({ label: 'Yesterday', items: groups.yesterday })
  if (groups.week.length) result.push({ label: 'This Week', items: groups.week })
  if (groups.older.length) result.push({ label: 'Older', items: groups.older })
  return result
}

export default function Sidebar({ conversations, activeId, onSelect, onCreate, onRename, collapsed, onToggle }) {
  const [editingId, setEditingId] = useState(null)
  const [editValue, setEditValue] = useState('')

  const startRename = (e, conv) => {
    e.stopPropagation()
    setEditingId(conv.id)
    setEditValue(conv.title)
  }

  const submitRename = (convId) => {
    if (editValue.trim()) onRename(convId, editValue.trim())
    setEditingId(null)
  }

  const handleKeyDown = (e, convId) => {
    if (e.key === 'Enter') submitRename(convId)
    if (e.key === 'Escape') setEditingId(null)
  }

  const groups = groupByDate(conversations)

  return (
    <aside className={`sidebar ${collapsed ? 'collapsed' : ''}`}>
      <div className="sidebar-header">
        <div className="sidebar-brand">
          <div className="sidebar-brand-icon">DL</div>
          <span className="sidebar-brand-text">DL2 Analytics</span>
          <button className="sidebar-toggle inside" onClick={onToggle} title="Collapse sidebar">
            ◁
          </button>
        </div>
        <button className="new-chat-btn" onClick={onCreate}>
          <span>+</span> New Chat
        </button>
      </div>

      <div className="conv-list">
        {groups.map(group => (
          <div key={group.label}>
            <div className="conv-group-label">{group.label}</div>
            {group.items.map(conv => (
              <div
                key={conv.id}
                className={`conv-item ${conv.id === activeId ? 'active' : ''}`}
                onClick={() => onSelect(conv.id)}
              >
                <div className="conv-icon">💬</div>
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
                    <div className="conv-actions">
                      <button className="conv-action-btn" onClick={e => startRename(e, conv)} title="Rename">
                        ✎
                      </button>
                    </div>
                  </>
                )}
              </div>
            ))}
          </div>
        ))}
        {conversations.length === 0 && (
          <p style={{ color: 'var(--text-tertiary)', padding: '16px', fontSize: '13px', textAlign: 'center' }}>
            No conversations yet
          </p>
        )}
      </div>

      <SchemaTree />

      <div className="sidebar-footer">
        <div className="sidebar-footer-row">
          <span className="sidebar-footer-label">Theme</span>
          <div className="theme-toggle">
            <button className="theme-toggle-btn active">Dark</button>
            <button className="theme-toggle-btn">Light</button>
          </div>
        </div>
      </div>
    </aside>
  )
}
