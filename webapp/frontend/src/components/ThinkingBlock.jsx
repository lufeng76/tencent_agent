import React, { useState, useEffect, useRef } from 'react'
import { useI18n } from '../i18n'

export default function ThinkingBlock({ items, isStreaming }) {
  const { t } = useI18n()
  const FUN_MESSAGES = [t('fun1'), t('fun2'), t('fun3'), t('fun4'), t('fun5'), t('fun6'), t('fun7'), t('fun8'), t('fun9'), t('fun10')]

  const [expanded, setExpanded] = useState(false)
  const [funIndex, setFunIndex] = useState(() => Math.floor(Math.random() * FUN_MESSAGES.length))
  const [elapsed, setElapsed] = useState(0)
  const startRef = useRef(null)

  useEffect(() => {
    if (!isStreaming) return
    if (!startRef.current) startRef.current = Date.now()
    const interval = setInterval(() => {
      setElapsed(Math.floor((Date.now() - startRef.current) / 1000))
    }, 1000)
    return () => clearInterval(interval)
  }, [isStreaming])

  useEffect(() => {
    if (!isStreaming) return
    const interval = setInterval(() => {
      setFunIndex(prev => (prev + 1) % FUN_MESSAGES.length)
    }, 2500)
    return () => clearInterval(interval)
  }, [isStreaming])

  const formatTime = (s) => {
    const m = Math.floor(s / 60)
    const sec = s % 60
    return m > 0 ? `${m}:${String(sec).padStart(2, '0')}` : `${sec}s`
  }

  const lastSummary = items.length > 0 ? items[items.length - 1].summary : ''
  const allDetail = items.map(it => it.detail || it.summary || '').filter(Boolean).join('\n\n')

  return (
    <div className="thinking-section">
      <div className="thinking-header" onClick={() => setExpanded(!expanded)}>
        <span className={`thinking-chevron ${expanded ? 'open' : ''}`}>▶</span>
        <span className="thinking-label">{t('thinking')}</span>
        {isStreaming && <span className="thinking-timer">{formatTime(elapsed)}</span>}
        {!expanded && lastSummary && (
          <span className="thinking-summary">{lastSummary}</span>
        )}
      </div>

      {isStreaming && !expanded && (
        <div className="thinking-status">
          <span className="thinking-status-dot" />
          {FUN_MESSAGES[funIndex]}
        </div>
      )}

      {expanded && allDetail && (
        <div className="thinking-detail">{allDetail}</div>
      )}
    </div>
  )
}
