import React, { useState, useEffect, useRef, useCallback } from 'react'
import Message from './Message'
import SampleQuestions from './SampleQuestions'

const STATUS_MESSAGES = [
  'Analyzing your question...',
  'Querying BigQuery...',
  'Crunching the numbers...',
  'Building the response...',
  'Almost there...',
]

export default function ChatWindow({ convId, convTitle, onTitleUpdate, sidebarCollapsed, onToggleSidebar }) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [streaming, setStreaming] = useState(false)
  const [loaded, setLoaded] = useState(false)
  const [statusIdx, setStatusIdx] = useState(0)
  const messagesEndRef = useRef(null)
  const abortRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(scrollToBottom, [messages, streaming])

  useEffect(() => {
    if (!streaming) return
    const interval = setInterval(() => {
      setStatusIdx(prev => (prev + 1) % STATUS_MESSAGES.length)
    }, 3000)
    return () => clearInterval(interval)
  }, [streaming])

  useEffect(() => {
    if (!convId) { setMessages([]); setLoaded(false); return }
    setLoaded(false)
    fetch(`/api/conversations/${convId}/messages`)
      .then(r => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`)
        return r.json()
      })
      .then(data => {
        const mapped = data
          .filter(m => m.role && (m.text || (m.parts && m.parts.length > 0)))
          .map(m => ({
            role: m.role,
            text: m.text || '',
            parts: m.parts || [],
          }))
        setMessages(mapped)
        setLoaded(true)
      })
      .catch(() => setLoaded(true))
  }, [convId])

  const sendMessage = useCallback(async (text) => {
    if (!text.trim() || !convId || streaming) return
    const userMsg = { role: 'user', text: text.trim() }
    const agentMsg = { role: 'agent', parts: [] }

    setMessages(prev => [...prev, userMsg, agentMsg])
    setInput('')
    setStreaming(true)
    setStatusIdx(0)

    const controller = new AbortController()
    abortRef.current = controller

    try {
      const resp = await fetch(`/api/conversations/${convId}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text.trim() }),
        signal: controller.signal,
      })

      if (!resp.ok) {
        throw new Error(`Server error: ${resp.status}`)
      }

      const reader = resp.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''
      let eventType = null

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop()

        for (const line of lines) {
          if (line.startsWith('event: ')) {
            eventType = line.slice(7).trim()
          } else if (line.startsWith('data: ') && eventType) {
            try {
              const data = JSON.parse(line.slice(6))
              setMessages(prev => {
                const updated = [...prev]
                const last = { ...updated[updated.length - 1] }
                last.parts = [...last.parts, { type: eventType, ...data }]
                updated[updated.length - 1] = last
                return updated
              })
            } catch {}
            eventType = null
          }
        }
      }
    } catch (err) {
      if (err.name !== 'AbortError') {
        setMessages(prev => {
          const updated = [...prev]
          const last = { ...updated[updated.length - 1] }
          last.parts = [...last.parts, { type: 'error', message: 'Connection failed. Try again.' }]
          updated[updated.length - 1] = last
          return updated
        })
      }
    }

    setStreaming(false)
    if (onTitleUpdate) onTitleUpdate()
  }, [convId, streaming, onTitleUpdate])

  const handleRetry = useCallback((msgIndex) => {
    const userMsgIndex = msgIndex - 1
    if (userMsgIndex >= 0 && messages[userMsgIndex]?.role === 'user') {
      setMessages(prev => prev.slice(0, userMsgIndex))
      sendMessage(messages[userMsgIndex].text)
    }
  }, [messages, sendMessage])

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage(input)
    }
  }

  const showSamples = loaded && messages.length === 0 && !streaming

  return (
    <main className="chat-area">
      <div className="chat-header">
        {sidebarCollapsed && (
          <button className="sidebar-toggle" onClick={onToggleSidebar} style={{ position: 'static' }}>
            ☰
          </button>
        )}
        <span className="chat-header-title">{convTitle || 'New Chat'}</span>
      </div>

      <div className="messages-container">
        <div className="messages-inner">
          {showSamples && <SampleQuestions onSelect={sendMessage} />}
          {messages.map((msg, i) => (
            <Message
              key={i}
              message={{
                ...msg,
                onRetry: msg.role === 'agent' ? () => handleRetry(i) : undefined,
              }}
              isStreaming={streaming && i === messages.length - 1 && msg.role === 'agent'}
            />
          ))}
          <div ref={messagesEndRef} />
        </div>
      </div>

      <div className="input-console">
        <div className="input-console-inner">
          {streaming && (
            <div className="agent-status-bar">
              <span className="agent-status-dot" />
              {STATUS_MESSAGES[statusIdx]}
            </div>
          )}
          <div className="input-glass">
            <input
              className="input-field"
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask anything about DL2 data..."
              disabled={streaming || !convId}
            />
            <button
              className="input-send-btn"
              onClick={() => sendMessage(input)}
              disabled={streaming || !input.trim() || !convId}
              title="Send"
            >
              ↑
            </button>
          </div>
        </div>
      </div>
    </main>
  )
}
