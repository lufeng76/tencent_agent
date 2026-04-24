import React, { useState, useMemo } from 'react'

function highlightSQL(sql) {
  const keywords = /\b(SELECT|FROM|WHERE|JOIN|LEFT|RIGHT|INNER|OUTER|CROSS|ON|AND|OR|NOT|IN|AS|WITH|GROUP|BY|ORDER|HAVING|LIMIT|OFFSET|UNION|ALL|DISTINCT|CASE|WHEN|THEN|ELSE|END|INSERT|UPDATE|DELETE|CREATE|DROP|ALTER|TABLE|INTO|VALUES|SET|IS|NULL|BETWEEN|LIKE|EXISTS|CAST|OVER|PARTITION|ROWS|RANGE|UNBOUNDED|PRECEDING|FOLLOWING|CURRENT|ROW|ASC|DESC|TRUE|FALSE|DATE|INTERVAL|EXTRACT|IF|STRUCT|ARRAY|UNNEST)\b/gi
  const functions = /\b(COUNT|SUM|AVG|MIN|MAX|COALESCE|CONCAT|SUBSTRING|LENGTH|TRIM|UPPER|LOWER|ROUND|FLOOR|CEIL|ABS|DATE_DIFF|DATE_ADD|DATE_SUB|DATE_TRUNC|FORMAT_DATE|PARSE_DATE|TIMESTAMP|ROW_NUMBER|RANK|DENSE_RANK|LAG|LEAD|FIRST_VALUE|LAST_VALUE|STRING_AGG|ARRAY_AGG|SAFE_DIVIDE|GENERATE_DATE_ARRAY|FORMAT_TIMESTAMP)\b/gi
  const strings = /('(?:[^'\\]|\\.)*')/g
  const numbers = /\b(\d+\.?\d*)\b/g
  const comments = /(--[^\n]*)/g

  let result = sql
  const tokens = []
  let id = 0

  const replaceWith = (regex, cls) => {
    result = result.replace(regex, (match) => {
      const placeholder = `\x00${id}\x00`
      tokens.push({ id: id++, html: `<span class="${cls}">${match}</span>` })
      return placeholder
    })
  }

  replaceWith(comments, 'cmt')
  replaceWith(strings, 'str')
  replaceWith(functions, 'fn')
  replaceWith(keywords, 'kw')
  replaceWith(numbers, 'num')

  for (const tok of tokens) {
    result = result.replace(`\x00${tok.id}\x00`, tok.html)
  }

  return result
}

export default function SqlBlock({ sql }) {
  const [expanded, setExpanded] = useState(false)
  const [copied, setCopied] = useState(false)

  const lineCount = sql.split('\n').length
  const shouldCollapse = lineCount > 6

  const highlighted = useMemo(() => highlightSQL(sql), [sql])

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(sql)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch {}
  }

  return (
    <div className="sql-section">
      <div className="sql-header">
        <span>SQL Query</span>
        <div className="sql-actions">
          <button className={`sql-action-btn ${copied ? 'copied' : ''}`} onClick={handleCopy}>
            {copied ? '✓ Copied' : 'Copy'}
          </button>
        </div>
      </div>
      <div className={`sql-code ${shouldCollapse && !expanded ? 'collapsed' : ''}`}>
        <pre dangerouslySetInnerHTML={{ __html: highlighted }} />
      </div>
      {shouldCollapse && (
        <button className="sql-expand-btn" onClick={() => setExpanded(!expanded)}>
          {expanded ? 'Collapse' : `Show all ${lineCount} lines`}
        </button>
      )}
    </div>
  )
}
