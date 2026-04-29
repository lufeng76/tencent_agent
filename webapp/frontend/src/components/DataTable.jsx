import React from 'react'
import { useI18n } from '../i18n'

export default function DataTable({ fields, rows }) {
  const { t } = useI18n()
  if (!fields || !rows || rows.length === 0) return null

  return (
    <div className="data-section">
      <div className="data-section-header">
        <span className="data-section-label">{t('results')}</span>
        <span className="data-row-count">{rows.length} {rows.length !== 1 ? t('rows') : t('row')}</span>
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
