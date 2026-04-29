import React, { useState, useEffect, useCallback } from 'react'
import Sidebar from './components/Sidebar'
import ChatWindow from './components/ChatWindow'

export default function App() {
  const [conversations, setConversations] = useState([])
  const [activeConvId, setActiveConvId] = useState(null)
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false)
  const [theme, setTheme] = useState(() => localStorage.getItem('dl2-theme') || 'dark')

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme)
    localStorage.setItem('dl2-theme', theme)
  }, [theme])

  const loadConversations = useCallback(() => {
    return fetch('/api/conversations')
      .then(r => r.json())
      .then(data => {
        setConversations(data)
        return data
      })
      .catch(err => { console.error(err); return [] })
  }, [])

  useEffect(() => {
    loadConversations().then(data => {
      if (data.length > 0) {
        setActiveConvId(data[0].id)
      } else {
        fetch('/api/conversations', { method: 'POST' })
          .then(r => r.json())
          .then(conv => {
            setActiveConvId(conv.id)
            loadConversations()
          })
          .catch(console.error)
      }
    })
  }, [])

  const handleCreate = () => {
    fetch('/api/conversations', { method: 'POST' })
      .then(r => r.json())
      .then(conv => {
        setActiveConvId(conv.id)
        loadConversations()
      })
      .catch(console.error)
  }

  const handleRename = (convId, title) => {
    fetch(`/api/conversations/${convId}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title }),
    })
      .then(() => loadConversations())
      .catch(console.error)
  }

  const handleDelete = (convId) => {
    const remaining = conversations.filter(c => c.id !== convId)
    setConversations(remaining)
    if (convId === activeConvId) {
      if (remaining.length > 0) {
        setActiveConvId(remaining[0].id)
      } else {
        setActiveConvId(null)
      }
    }
    fetch(`/api/conversations/${convId}`, { method: 'DELETE' })
      .then(r => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`)
        loadConversations().then(data => {
          if (data.length === 0) handleCreate()
        })
      })
      .catch(err => {
        console.error(err)
        loadConversations()
      })
  }

  const activeConv = conversations.find(c => c.id === activeConvId)

  return (
    <div className="app-layout">
      <Sidebar
        conversations={conversations}
        activeId={activeConvId}
        onSelect={setActiveConvId}
        onCreate={handleCreate}
        onRename={handleRename}
        onDelete={handleDelete}
        collapsed={sidebarCollapsed}
        onToggle={() => setSidebarCollapsed(prev => !prev)}
        theme={theme}
        onThemeChange={setTheme}
      />
      <ChatWindow
        convId={activeConvId}
        convTitle={activeConv?.title}
        onTitleUpdate={loadConversations}
        onAutoTitle={(convId, title) => {
          setConversations(prev => prev.map(c => c.id === convId ? { ...c, title } : c))
          handleRename(convId, title)
        }}
        sidebarCollapsed={sidebarCollapsed}
        onToggleSidebar={() => setSidebarCollapsed(prev => !prev)}
      />
    </div>
  )
}
