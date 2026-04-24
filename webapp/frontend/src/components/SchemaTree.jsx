import React, { useState, useEffect } from 'react'

export default function SchemaTree() {
  const [schema, setSchema] = useState(null)
  const [expanded, setExpanded] = useState({})
  const [visible, setVisible] = useState(false)

  useEffect(() => {
    fetch('/api/schema')
      .then(r => r.json())
      .then(setSchema)
      .catch(() => setSchema({ tables: [] }))
  }, [])

  const toggle = (name) => {
    setExpanded(prev => ({ ...prev, [name]: !prev[name] }))
  }

  return (
    <div className="schema-section">
      <h3 onClick={() => setVisible(!visible)}>
        <span className={`schema-toggle-icon ${visible ? 'open' : ''}`}>▶</span>
        Data Schema
        {schema && <span style={{ opacity: 0.5, marginLeft: 4 }}>({schema.tables.length})</span>}
      </h3>
      {visible && schema && schema.tables.map(table => (
        <div className="schema-table" key={table.name}>
          <div className="schema-table-name" onClick={() => toggle(table.name)}>
            <span className="schema-table-icon">{expanded[table.name] ? '▾' : '▸'}</span>
            {table.name}
          </div>
          {expanded[table.name] && (
            <div className="schema-columns">
              {table.columns.map(col => (
                <div className="schema-col" key={col.name}>
                  <span>{col.name}</span>
                  <span className="schema-col-type">{col.type}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      ))}
      {visible && !schema && (
        <p style={{ color: 'var(--text-tertiary)', padding: '8px', fontSize: '12px' }}>
          Loading...
        </p>
      )}
    </div>
  )
}
