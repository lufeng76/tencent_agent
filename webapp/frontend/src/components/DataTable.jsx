import React from 'react'

export default function DataTable({ fields, rows }) {
  if (!fields || !rows || rows.length === 0) return null

  return (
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
  )
}
