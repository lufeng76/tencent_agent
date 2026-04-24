import React from 'react'

const QUESTIONS = [
  { icon: '❓', text: 'What questions may I ask?' },
  { icon: '📊', text: 'What is the daily active user count by platform for the last 30 days?' },
  { icon: '💰', text: 'Show me the monthly pay rate and ARPPU across all platforms' },
]

export default function SampleQuestions({ onSelect }) {
  return (
    <div className="sample-container">
      <div className="sample-heading">
        <div className="sample-title">DL2 Analytics Agent</div>
        <div className="sample-subtitle">Ask questions about Dying Light 2 player data</div>
      </div>
      <div className="sample-grid">
        {QUESTIONS.map((q, i) => (
          <div key={i} className="sample-card" onClick={() => onSelect(q.text)}>
            <div className="sample-card-icon">{q.icon}</div>
            <span>{q.text}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
