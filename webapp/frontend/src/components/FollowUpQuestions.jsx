import React from 'react'
import { useI18n } from '../i18n'

export default function FollowUpQuestions({ questions, onSelect }) {
  const { t } = useI18n()
  if (!questions || questions.length === 0) return null

  return (
    <div className="followup-section">
      <div className="followup-header">
        <div className="followup-icon">
          <svg viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round">
            <circle cx="8" cy="8" r="6.5" />
            <circle cx="8" cy="8" r="2" />
            <line x1="8" y1="1" x2="8" y2="3.5" />
            <line x1="8" y1="12.5" x2="8" y2="15" />
            <line x1="1" y1="8" x2="3.5" y2="8" />
            <line x1="12.5" y1="8" x2="15" y2="8" />
          </svg>
        </div>
        <span className="followup-label">{t('followUp')}</span>
      </div>
      <div className="followup-list">
        {questions.map((q, i) => (
          <button
            key={i}
            className="followup-btn"
            style={{ animationDelay: `${i * 80}ms` }}
            onClick={() => onSelect && onSelect(q)}
          >
            <span className="followup-text">{q}</span>
            <span className="followup-arrow">→</span>
          </button>
        ))}
      </div>
    </div>
  )
}
