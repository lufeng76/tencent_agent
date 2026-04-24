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

export default function ThinkingBlock({ summary, detail, isStreaming }) {
  const [expanded, setExpanded] = useState(false)
  const [funIndex, setFunIndex] = useState(() => Math.floor(Math.random() * FUN_MESSAGES.length))

  useEffect(() => {
    if (!isStreaming) return
    const interval = setInterval(() => {
      setFunIndex(prev => (prev + 1) % FUN_MESSAGES.length)
    }, 2500)
    return () => clearInterval(interval)
  }, [isStreaming])

  return (
    <div>
      <div className="thinking-header" onClick={() => setExpanded(!expanded)}>
        <span className={`thinking-arrow ${expanded ? 'expanded' : ''}`}>▶</span>
        <span>Thinking...</span>
        {summary && <span style={{ marginLeft: '0.5rem', fontSize: '0.8rem' }}>{summary}</span>}
      </div>
      {isStreaming && !expanded && (
        <div className="fun-status">
          {'🤔 '}{FUN_MESSAGES[funIndex]}
        </div>
      )}
      {expanded && detail && (
        <div className="thinking-detail">{detail}</div>
      )}
    </div>
  )
}
