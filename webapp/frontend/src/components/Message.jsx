import React from 'react'
import ThinkingBlock from './ThinkingBlock'
import SqlBlock from './SqlBlock'
import DataTable from './DataTable'
import ChartBlock from './ChartBlock'

export default function Message({ message, isStreaming }) {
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
              return <div key={i} className="final-text">{part.text}</div>
            case 'error':
              return (
                <div key={i} className="message-error">
                  <span className="message-error-icon">⚠</span>
                  <span>{part.message}</span>
                  {message.onRetry && (
                    <button className="retry-btn" onClick={message.onRetry}>Retry</button>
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
