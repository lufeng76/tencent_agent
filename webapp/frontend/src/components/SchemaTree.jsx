import React, { useState, useEffect } from 'react'

export default function SchemaTree() {
  const [schema, setSchema] = useState(null)
  const [expanded, setExpanded] = useState({})
  const [visible, setVisible] = useState(true)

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
        {visible ? '▾' : '▸'} Tables
      </h3>
      {visible && schema && schema.tables.map(table => (
        <div className="schema-table" key={table.name}>
          <div className="schema-table-name" onClick={() => toggle(table.name)}>
            {expanded[table.name] ? '▾' : '▸'} {table.name}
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
        <p style={{ color: 'var(--muted)', padding: '0.5rem', fontSize: '0.8rem' }}>
          Loading schema...
        </p>
      )}
    </div>
  )
}
