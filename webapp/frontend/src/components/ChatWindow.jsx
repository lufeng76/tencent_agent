import React, { useState, useEffect, useRef, useCallback } from 'react'
import Message from './Message'
import SampleQuestions from './SampleQuestions'
import { useI18n } from '../i18n'

export default function ChatWindow({ convId, convTitle, onTitleUpdate, onAutoTitle, sidebarCollapsed, onToggleSidebar }) {
  const { t } = useI18n()

  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [streaming, setStreaming] = useState(false)
  const [loaded, setLoaded] = useState(false)
  const messagesEndRef = useRef(null)
  const abortRef = useRef(null)
  const streamingRef = useRef(false)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(scrollToBottom, [messages, streaming])

  useEffect(() => {
    if (!convId) { setMessages([]); setLoaded(false); return }
    setLoaded(false)
    let stale = false
    fetch(`/api/conversations/${convId}/messages`)
      .then(r => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`)
        return r.json()
      })
      .then(data => {
        if (stale || streamingRef.current) return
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
      .catch(() => { if (!stale) setLoaded(true) })
    return () => { stale = true }
  }, [convId])

  const sendMessage = useCallback(async (text) => {
    if (!text.trim() || !convId || streaming) return
    const userMsg = { role: 'user', text: text.trim() }
    const agentMsg = { role: 'agent', parts: [] }

    setMessages(prev => [...prev, userMsg, agentMsg])
    setInput('')
    setStreaming(true)
    streamingRef.current = true

    if (onAutoTitle && (!convTitle || convTitle === 'New Chat')) {
      onAutoTitle(convId, text.trim().slice(0, 60))
    }

    const controller = new AbortController()
    abortRef.current = controller
    let contentReceived = false

    const appendPart = (type, data) => {
      if (type === 'done') return
      if (type === 'thinking' || type === 'data' || type === 'chart' || type === 'final' || type === 'followup') {
        contentReceived = true
      }
      setMessages(prev => {
        const updated = [...prev]
        const last = { ...updated[updated.length - 1] }
        const parts = [...last.parts]

        if (type === 'followup') {
          const existing = parts.findIndex(p => p.type === 'followup')
          if (existing !== -1) {
            parts[existing] = { ...parts[existing], questions: [...parts[existing].questions, ...data.questions] }
          } else {
            parts.push({ type, ...data })
          }
        } else {
          parts.push({ type, ...data })
        }

        last.parts = parts
        updated[updated.length - 1] = last
        return updated
      })
    }

    const processLines = (lines, eventTypeRef) => {
      for (const line of lines) {
        if (line.startsWith('event: ')) {
          eventTypeRef.current = line.slice(7).trim()
        } else if (line.startsWith('data: ') && eventTypeRef.current) {
          try {
            const data = JSON.parse(line.slice(6))
            appendPart(eventTypeRef.current, data)
          } catch (e) {
            console.warn('SSE JSON parse error:', e, line)
          }
          eventTypeRef.current = null
        }
      }
    }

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
      const eventTypeRef = { current: null }

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop()
        processLines(lines, eventTypeRef)
      }

      if (buffer.trim()) {
        processLines(buffer.split('\n'), eventTypeRef)
      }
    } catch (err) {
      if (err.name !== 'AbortError') {
        appendPart('error', { message: 'Connection failed. Try again.' })
      }
    }

    setStreaming(false)
    streamingRef.current = false

    if (!contentReceived) {
      try {
        const resp = await fetch(`/api/conversations/${convId}/messages`)
        if (resp.ok) {
          const data = await resp.json()
          const mapped = data
            .filter(m => m.role && (m.text || (m.parts && m.parts.length > 0)))
            .map(m => ({
              role: m.role,
              text: m.text || '',
              parts: m.parts || [],
            }))
          if (mapped.length > 0) {
            setMessages(mapped)
          }
        }
      } catch {}
    }

    if (onTitleUpdate) onTitleUpdate()
  }, [convId, convTitle, streaming, onTitleUpdate, onAutoTitle])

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
        <span className="chat-header-title">{convTitle || t('newChat')}</span>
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
              onFollowUp={!streaming ? sendMessage : undefined}
            />
          ))}
          <div ref={messagesEndRef} />
        </div>
      </div>

      <div className="input-console">
        <div className="input-console-inner">
          <div className="input-glass">
            <input
              className="input-field"
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={t('inputPlaceholder')}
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
