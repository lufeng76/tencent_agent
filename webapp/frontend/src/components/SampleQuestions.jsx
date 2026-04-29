import React from 'react'
import { useI18n } from '../i18n'

export default function SampleQuestions({ onSelect }) {
  const { t } = useI18n()

  const questions = [
    { icon: '❓', text: t('sampleQ1') },
    { icon: '📊', text: t('sampleQ2') },
    { icon: '💰', text: t('sampleQ3') },
  ]

  return (
    <div className="sample-container">
      <div className="sample-heading">
        <div className="sample-title">{t('sampleTitle')}</div>
        <div className="sample-subtitle">{t('sampleSubtitle')}</div>
      </div>
      <div className="sample-grid">
        {questions.map((q, i) => (
          <div key={i} className="sample-card" onClick={() => onSelect(q.text)}>
            <div className="sample-card-icon">{q.icon}</div>
            <span>{q.text}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
