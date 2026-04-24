import React from 'react'

export default function App() {
  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-header">
          <h2>DL2 Analytics</h2>
          <button className="new-chat-btn">+ New Chat</button>
        </div>
        <div className="conv-list">
          <p style={{ color: 'var(--muted)', padding: '1rem', fontSize: '0.85rem' }}>
            Loading conversations...
          </p>
        </div>
      </aside>
      <main className="chat-area">
        <div className="chat-header">New Chat</div>
        <div className="messages-container">
          <p style={{ color: 'var(--muted)', textAlign: 'center', marginTop: '2rem' }}>
            Chat UI coming soon
          </p>
        </div>
        <div className="input-bar">
          <input placeholder="Ask a question..." disabled />
          <button className="send-btn" disabled>Send</button>
        </div>
      </main>
    </div>
  )
}
