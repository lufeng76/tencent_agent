import React, { useState } from 'react'
import SchemaTree from './SchemaTree'
import { useI18n } from '../i18n'

function groupByDate(conversations, t) {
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
  if (groups.today.length) result.push({ label: t('today'), items: groups.today })
  if (groups.yesterday.length) result.push({ label: t('yesterday'), items: groups.yesterday })
  if (groups.week.length) result.push({ label: t('thisWeek'), items: groups.week })
  if (groups.older.length) result.push({ label: t('older'), items: groups.older })
  return result
}

export default function Sidebar({ conversations, activeId, onSelect, onCreate, onRename, onDelete, collapsed, onToggle, theme, onThemeChange }) {
  const { t, lang, setLang } = useI18n()
  const [editingId, setEditingId] = useState(null)
  const [editValue, setEditValue] = useState('')
  const [deleteTarget, setDeleteTarget] = useState(null)

  const startRename = (e, conv) => {
    e.stopPropagation()
    setEditingId(conv.id)
    setEditValue(conv.title)
  }

  const submitRename = (convId) => {
    if (editValue.trim()) onRename(convId, editValue.trim())
    setEditingId(null)
  }

  const handleDeleteClick = (e, convId) => {
    e.stopPropagation()
    setDeleteTarget(convId)
  }

  const confirmDelete = () => {
    if (deleteTarget) onDelete(deleteTarget)
    setDeleteTarget(null)
  }

  const handleKeyDown = (e, convId) => {
    if (e.key === 'Enter') submitRename(convId)
    if (e.key === 'Escape') setEditingId(null)
  }

  const groups = groupByDate(conversations, t)

  return (
    <aside className={`sidebar ${collapsed ? 'collapsed' : ''}`}>
      <div className="sidebar-header">
        <div className="sidebar-brand">
          <div className="sidebar-brand-icon">
            <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <circle cx="12" cy="12" r="10" />
              <circle cx="12" cy="12" r="3" />
              <line x1="12" y1="2" x2="12" y2="9" />
              <line x1="5.64" y1="18.36" x2="10.17" y2="13.83" />
              <line x1="18.36" y1="18.36" x2="13.83" y2="13.83" />
            </svg>
          </div>
          <span className="sidebar-brand-text">{t('brand')}</span>
          <button className="sidebar-collapse-btn" onClick={onToggle} title={t('collapse')}>
            <svg viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
              <polyline points="10 3 5 8 10 13" />
            </svg>
          </button>
        </div>
      </div>

      <div className="sidebar-new-chat">
        <button className="new-chat-btn" onClick={onCreate}>
          <svg viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round">
            <line x1="8" y1="3" x2="8" y2="13" />
            <line x1="3" y1="8" x2="13" y2="8" />
          </svg>
          {t('newChat')}
        </button>
      </div>

      <div className="conv-list">
        {groups.map(group => (
          <div key={group.label} className="conv-group">
            <div className="conv-group-label">{group.label}</div>
            {group.items.map(conv => (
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
                    <div className="conv-actions">
                      <button className="conv-action-btn" onClick={e => startRename(e, conv)} title={t('rename')}>
                        <svg viewBox="0 0 14 14" width="12" height="12" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                          <path d="M8.5 2.5l3 3L4 13H1v-3z" />
                        </svg>
                      </button>
                      <button className="conv-action-btn conv-delete-btn" onClick={e => handleDeleteClick(e, conv.id)} title={t('delete')}>
                        <svg viewBox="0 0 14 14" width="12" height="12" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                          <line x1="3" y1="3" x2="11" y2="11" />
                          <line x1="11" y1="3" x2="3" y2="11" />
                        </svg>
                      </button>
                    </div>
                  </>
                )}
              </div>
            ))}
          </div>
        ))}
        {conversations.length === 0 && (
          <div className="conv-empty">{t('noConversations')}</div>
        )}
      </div>

      <SchemaTree />

      <div className="sidebar-footer">
        <div className="sidebar-footer-controls">
          <div className="sidebar-segmented">
            <button
              className={`sidebar-seg-btn ${lang === 'en' ? 'active' : ''}`}
              onClick={() => setLang('en')}
            >EN</button>
            <button
              className={`sidebar-seg-btn ${lang === 'zh' ? 'active' : ''}`}
              onClick={() => setLang('zh')}
            >中文</button>
          </div>
          <div className="sidebar-segmented">
            <button
              className={`sidebar-seg-btn ${theme === 'dark' ? 'active' : ''}`}
              onClick={() => onThemeChange('dark')}
              title={t('dark')}
            >
              <svg viewBox="0 0 16 16" width="13" height="13" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round">
                <path d="M13.5 8.5a5.5 5.5 0 1 1-6-6 4.5 4.5 0 0 0 6 6z" />
              </svg>
            </button>
            <button
              className={`sidebar-seg-btn ${theme === 'light' ? 'active' : ''}`}
              onClick={() => onThemeChange('light')}
              title={t('light')}
            >
              <svg viewBox="0 0 16 16" width="13" height="13" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="8" cy="8" r="3" />
                <line x1="8" y1="1.5" x2="8" y2="3" />
                <line x1="8" y1="13" x2="8" y2="14.5" />
                <line x1="2.5" y1="3.5" x2="3.6" y2="4.6" />
                <line x1="12.4" y1="11.4" x2="13.5" y2="12.5" />
                <line x1="1.5" y1="8" x2="3" y2="8" />
                <line x1="13" y1="8" x2="14.5" y2="8" />
                <line x1="2.5" y1="12.5" x2="3.6" y2="11.4" />
                <line x1="12.4" y1="4.6" x2="13.5" y2="3.5" />
              </svg>
            </button>
          </div>
        </div>
      </div>
      {deleteTarget && (
        <div className="delete-modal-overlay" onClick={() => setDeleteTarget(null)}>
          <div className="delete-modal" onClick={e => e.stopPropagation()}>
            <div className="delete-modal-icon">
              <svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="12" r="10" />
                <line x1="12" y1="8" x2="12" y2="12" />
                <line x1="12" y1="16" x2="12.01" y2="16" />
              </svg>
            </div>
            <p className="delete-modal-text">{t('deleteConfirm')}</p>
            <div className="delete-modal-actions">
              <button className="delete-modal-btn cancel" onClick={() => setDeleteTarget(null)}>{t('cancel')}</button>
              <button className="delete-modal-btn confirm" onClick={confirmDelete}>{t('deleteBtn')}</button>
            </div>
          </div>
        </div>
      )}
    </aside>
  )
}
