import React from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import ThinkingBlock from './ThinkingBlock'
import SqlBlock from './SqlBlock'
import DataTable from './DataTable'
import ChartBlock from './ChartBlock'
import FollowUpQuestions from './FollowUpQuestions'
import { useI18n } from '../i18n'

export default function Message({ message, isStreaming, onFollowUp }) {
  const { t } = useI18n()

  if (message.role === 'user') {
    return (
      <div className="message user">
        <div className="user-bubble">{message.text}</div>
      </div>
    )
  }

  const parts = message.parts || []
  const hasContent = parts.some(p => p.type === 'data' || p.type === 'chart' || p.type === 'final')
  const thinkingParts = parts.filter(p => p.type === 'thinking')
  const otherParts = parts.filter(p => p.type !== 'thinking')

  return (
    <div className="message agent">
      <div className="agent-avatar">
        <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
          <rect x="4" y="8" width="16" height="12" rx="2" />
          <line x1="12" y1="2" x2="12" y2="8" />
          <circle cx="12" cy="2" r="1" fill="currentColor" stroke="none" />
          <circle cx="9" cy="13" r="1.5" />
          <circle cx="15" cy="13" r="1.5" />
          <path d="M9 17h6" />
          <line x1="2" y1="13" x2="4" y2="13" />
          <line x1="20" y1="13" x2="22" y2="13" />
        </svg>
      </div>
      <div className="agent-card">
        {thinkingParts.length > 0 && (
          <ThinkingBlock
            items={thinkingParts}
            isStreaming={isStreaming && !hasContent}
          />
        )}

        {otherParts.map((part, i) => {
          switch (part.type) {
            case 'data':
              return (
                <React.Fragment key={i}>
                  {part.generated_sql && <SqlBlock sql={part.generated_sql} />}
                  {part.result && (
                    <DataTable fields={part.result.fields} rows={part.result.rows} />
                  )}
                </React.Fragment>
              )
            case 'chart':
              return <ChartBlock key={i} vegaConfig={part.vega_config} />
            case 'final':
              return (
                <div key={i} className="final-text">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>{part.text}</ReactMarkdown>
                </div>
              )
            case 'followup':
              return <FollowUpQuestions key={i} questions={part.questions} onSelect={onFollowUp} />
            case 'error':
              return (
                <div key={i} className="message-error">
                  <span className="message-error-icon">⚠</span>
                  <span>{part.message}</span>
                  {message.onRetry && (
                    <button className="retry-btn" onClick={message.onRetry}>{t('retry')}</button>
                  )}
                </div>
              )
            default:
              return null
          }
        })}

        {isStreaming && parts.length === 0 && (
          <div className="agent-loading">
            <div className="agent-loading-dots">
              <span className="agent-loading-dot" />
              <span className="agent-loading-dot" />
              <span className="agent-loading-dot" />
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
