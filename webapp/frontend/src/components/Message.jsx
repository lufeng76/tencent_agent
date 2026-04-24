import React from 'react'
import ThinkingBlock from './ThinkingBlock'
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

  return (
    <div className="message agent">
      <div className="agent-block">
        {parts.map((part, i) => {
          switch (part.type) {
            case 'thinking':
              return (
                <ThinkingBlock
                  key={i}
                  summary={part.summary}
                  detail={part.detail}
                  isStreaming={isStreaming && !hasContent}
                />
              )
            case 'data':
              return (
                <React.Fragment key={i}>
                  {part.generated_sql && (
                    <div className="sql-block">
                      <pre><code>{part.generated_sql}</code></pre>
                    </div>
                  )}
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
                  {part.message}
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
          <div className="fun-status">{'🤔 '}Waking up the agent...</div>
        )}
      </div>
    </div>
  )
}
