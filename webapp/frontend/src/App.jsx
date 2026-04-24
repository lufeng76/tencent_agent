import React, { useState, useEffect, useCallback } from 'react'
import Sidebar from './components/Sidebar'
import ChatWindow from './components/ChatWindow'

export default function App() {
  const [conversations, setConversations] = useState([])
  const [activeConvId, setActiveConvId] = useState(null)
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false)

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

  const activeConv = conversations.find(c => c.id === activeConvId)

  return (
    <div className="app-layout">
      <Sidebar
        conversations={conversations}
        activeId={activeConvId}
        onSelect={setActiveConvId}
        onCreate={handleCreate}
        onRename={handleRename}
        collapsed={sidebarCollapsed}
        onToggle={() => setSidebarCollapsed(prev => !prev)}
      />
      <ChatWindow
        convId={activeConvId}
        convTitle={activeConv?.title}
        onTitleUpdate={loadConversations}
        sidebarCollapsed={sidebarCollapsed}
        onToggleSidebar={() => setSidebarCollapsed(prev => !prev)}
      />
    </div>
  )
}
