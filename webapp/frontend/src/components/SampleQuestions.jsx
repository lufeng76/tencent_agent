import React from 'react'

const QUESTIONS = [
  'What questions may I ask?',
  'What is the daily active user count by platform for the last 30 days?',
  'Show me the monthly pay rate and ARPPU across all platforms',
]

export default function SampleQuestions({ onSelect }) {
  return (
    <div className="sample-questions">
      <h2>Start a conversation</h2>
      {QUESTIONS.map((q, i) => (
        <div key={i} className="sample-card" onClick={() => onSelect(q)}>
          {q}
        </div>
      ))}
    </div>
  )
}
