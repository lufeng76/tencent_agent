import React, { useState, useMemo } from 'react'
import { useI18n } from '../i18n'

const KW = new Set([
  'SELECT','FROM','WHERE','JOIN','LEFT','RIGHT','INNER','OUTER','CROSS','ON',
  'AND','OR','NOT','IN','AS','WITH','GROUP','BY','ORDER','HAVING','LIMIT',
  'OFFSET','UNION','ALL','DISTINCT','CASE','WHEN','THEN','ELSE','END',
  'INSERT','UPDATE','DELETE','CREATE','DROP','ALTER','TABLE','INTO','VALUES',
  'SET','IS','NULL','BETWEEN','LIKE','EXISTS','CAST','OVER','PARTITION',
  'ROWS','RANGE','UNBOUNDED','PRECEDING','FOLLOWING','CURRENT','ROW','ASC',
  'DESC','TRUE','FALSE','DATE','INTERVAL','EXTRACT','IF','STRUCT','ARRAY',
  'UNNEST','EXCEPT','INTERSECT','RECURSIVE','LATERAL','FETCH','NEXT','ONLY',
])

const FN = new Set([
  'COUNT','SUM','AVG','MIN','MAX','COALESCE','CONCAT','SUBSTRING','LENGTH',
  'TRIM','UPPER','LOWER','ROUND','FLOOR','CEIL','ABS','DATE_DIFF','DATE_ADD',
  'DATE_SUB','DATE_TRUNC','FORMAT_DATE','PARSE_DATE','TIMESTAMP','ROW_NUMBER',
  'RANK','DENSE_RANK','LAG','LEAD','FIRST_VALUE','LAST_VALUE','STRING_AGG',
  'ARRAY_AGG','SAFE_DIVIDE','GENERATE_DATE_ARRAY','FORMAT_TIMESTAMP',
  'TIMESTAMP_DIFF','TIMESTAMP_ADD','TIMESTAMP_SUB','CURRENT_DATE',
  'CURRENT_TIMESTAMP','DATE_FORMAT','IFNULL','NULLIF','GREATEST','LEAST',
])

function tokenize(sql) {
  const tokens = []
  let i = 0
  while (i < sql.length) {
    if (sql[i] === '-' && sql[i + 1] === '-') {
      let end = sql.indexOf('\n', i)
      if (end === -1) end = sql.length
      tokens.push({ type: 'cmt', text: sql.slice(i, end) })
      i = end
    } else if (sql[i] === "'") {
      let j = i + 1
      while (j < sql.length && sql[j] !== "'") {
        if (sql[j] === '\\') j++
        j++
      }
      tokens.push({ type: 'str', text: sql.slice(i, j + 1) })
      i = j + 1
    } else if (sql[i] === '`') {
      let j = sql.indexOf('`', i + 1)
      if (j === -1) j = sql.length - 1
      tokens.push({ type: 'ident', text: sql.slice(i, j + 1) })
      i = j + 1
    } else if (/[a-zA-Z_]/.test(sql[i])) {
      let j = i
      while (j < sql.length && /[a-zA-Z0-9_]/.test(sql[j])) j++
      const word = sql.slice(i, j)
      const upper = word.toUpperCase()
      if (KW.has(upper)) tokens.push({ type: 'kw', text: word })
      else if (FN.has(upper)) tokens.push({ type: 'fn', text: word })
      else tokens.push({ type: 'plain', text: word })
      i = j
    } else if (/[0-9]/.test(sql[i]) || (sql[i] === '.' && i + 1 < sql.length && /[0-9]/.test(sql[i + 1]))) {
      let j = i
      while (j < sql.length && /[0-9.]/.test(sql[j])) j++
      tokens.push({ type: 'num', text: sql.slice(i, j) })
      i = j
    } else {
      let j = i
      while (j < sql.length && !/[a-zA-Z_0-9'`\-]/.test(sql[j])) j++
      if (j === i) j = i + 1
      tokens.push({ type: 'plain', text: sql.slice(i, j) })
      i = j
    }
  }
  return tokens
}

function escapeHtml(s) {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
}

function highlightSQL(sql) {
  return tokenize(sql)
    .map(t => {
      const safe = escapeHtml(t.text)
      if (t.type === 'plain' || t.type === 'ident') return safe
      return `<span class="${t.type}">${safe}</span>`
    })
    .join('')
}

export default function SqlBlock({ sql }) {
  const { t } = useI18n()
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
        <span>{t('sqlQuery')}</span>
        <div className="sql-actions">
          <button className={`sql-action-btn ${copied ? 'copied' : ''}`} onClick={handleCopy}>
            {copied ? t('copied') : t('copy')}
          </button>
        </div>
      </div>
      <div className={`sql-code ${shouldCollapse && !expanded ? 'collapsed' : ''}`}>
        <pre dangerouslySetInnerHTML={{ __html: highlighted }} />
      </div>
      {shouldCollapse && (
        <button className="sql-expand-btn" onClick={() => setExpanded(!expanded)}>
          {expanded ? t('collapse_code') : t('showAllLines', { n: lineCount })}
        </button>
      )}
    </div>
  )
}
