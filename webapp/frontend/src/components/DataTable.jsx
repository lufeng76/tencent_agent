import React from 'react'

export default function DataTable({ fields, rows }) {
  if (!fields || !rows || rows.length === 0) return null

  return (
    <div className="data-section">
      <div className="data-section-header">
        <span className="data-section-label">Results</span>
        <span className="data-row-count">{rows.length} row{rows.length !== 1 ? 's' : ''}</span>
      </div>
      <div className="data-table-container">
        <table className="data-table">
          <thead>
            <tr>
              {fields.map(f => <th key={f}>{f}</th>)}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, i) => (
              <tr key={i}>
                {fields.map(f => <td key={f}>{row[f] ?? ''}</td>)}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
