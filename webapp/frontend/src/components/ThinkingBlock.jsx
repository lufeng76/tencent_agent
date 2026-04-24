import React, { useState, useEffect } from 'react'

const FUN_MESSAGES = [
  'Crunching numbers at the speed of light...',
  'Asking BigQuery nicely...',
  'Counting all the zombies...',
  'Bribing the database with cookies...',
  'Teaching SQL to a parrot...',
  'Rolling a D20 for query optimization...',
  'Summoning the data spirits...',
  'Negotiating with the data warehouse...',
  'Polishing the query crystals...',
  'Herding data into neat little rows...',
]

export default function ThinkingBlock({ items, isStreaming }) {
  const [expanded, setExpanded] = useState(false)
  const [funIndex, setFunIndex] = useState(() => Math.floor(Math.random() * FUN_MESSAGES.length))

  useEffect(() => {
    if (!isStreaming) return
    const interval = setInterval(() => {
      setFunIndex(prev => (prev + 1) % FUN_MESSAGES.length)
    }, 2500)
    return () => clearInterval(interval)
  }, [isStreaming])

  const lastSummary = items.length > 0 ? items[items.length - 1].summary : ''
  const allDetail = items.map(it => it.detail || it.summary || '').filter(Boolean).join('\n\n')

  return (
    <div className="thinking-section">
      <div className="thinking-header" onClick={() => setExpanded(!expanded)}>
        <span className={`thinking-chevron ${expanded ? 'open' : ''}`}>▶</span>
        <span className="thinking-label">Thinking</span>
        {!expanded && lastSummary && (
          <span className="thinking-summary">— {lastSummary}</span>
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
