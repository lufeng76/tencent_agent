import React, { useRef, useEffect, useState } from 'react'
import vegaEmbed from 'vega-embed'
import { useI18n } from '../i18n'

const THEME_CONFIGS = {
  dark: {
    axis: { labelColor: '#8892b0', titleColor: '#e4e8f1', gridColor: '#1e2844', domainColor: '#1e2844', tickColor: '#1e2844' },
    legend: { labelColor: '#8892b0', titleColor: '#e4e8f1' },
    title: { color: '#e4e8f1' },
    view: { stroke: '#1e2844' },
  },
  light: {
    axis: { labelColor: '#4a5068', titleColor: '#1a1d2b', gridColor: '#e2e5ee', domainColor: '#e2e5ee', tickColor: '#e2e5ee' },
    legend: { labelColor: '#4a5068', titleColor: '#1a1d2b' },
    title: { color: '#1a1d2b' },
    view: { stroke: '#e2e5ee' },
  },
}

export default function ChartBlock({ vegaConfig }) {
  const { t } = useI18n()
  const containerRef = useRef(null)
  const modalRef = useRef(null)
  const [fullscreen, setFullscreen] = useState(false)

  const getTheme = () => document.documentElement.getAttribute('data-theme') || 'dark'

  const themedSpec = (spec) => {
    const tc = THEME_CONFIGS[getTheme()] || THEME_CONFIGS.dark
    return {
      ...spec,
      background: 'transparent',
      config: {
        ...spec.config,
        axis: { ...tc.axis, ...(spec.config?.axis || {}) },
        legend: { ...tc.legend, ...(spec.config?.legend || {}) },
        title: { ...tc.title, ...(spec.config?.title || {}) },
        view: { ...tc.view, ...(spec.config?.view || {}) },
      },
    }
  }

  useEffect(() => {
    if (!containerRef.current || !vegaConfig) return
    vegaEmbed(containerRef.current, themedSpec(vegaConfig), {
      actions: false,
    }).catch(console.error)
  }, [vegaConfig])

  useEffect(() => {
    if (!fullscreen || !modalRef.current || !vegaConfig) return
    vegaEmbed(modalRef.current, themedSpec({ ...vegaConfig, width: 'container', height: 500 }), {
      actions: false,
    }).catch(console.error)
  }, [fullscreen, vegaConfig])

  return (
    <>
      <div className="chart-section">
        <div className="chart-header">
          <span className="chart-label">{t('chart')}</span>
          <button className="chart-fullscreen-btn" onClick={() => setFullscreen(true)}>
            ⛶ {t('fullscreen')}
          </button>
        </div>
        <div className="chart-container" ref={containerRef} />
      </div>

      {fullscreen && (
        <div className="chart-modal-overlay" onClick={() => setFullscreen(false)}>
          <div className="chart-modal-content" onClick={e => e.stopPropagation()}>
            <div className="chart-modal-header">
              <span className="chart-modal-title">{t('chartView')}</span>
              <button className="chart-modal-close" onClick={() => setFullscreen(false)}>✕</button>
            </div>
            <div ref={modalRef} style={{ width: '100%' }} />
          </div>
        </div>
      )}
    </>
  )
}
