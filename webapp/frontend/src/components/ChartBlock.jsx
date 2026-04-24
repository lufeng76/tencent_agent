import React, { useRef, useEffect, useState } from 'react'
import vegaEmbed from 'vega-embed'

export default function ChartBlock({ vegaConfig }) {
  const containerRef = useRef(null)
  const modalRef = useRef(null)
  const [fullscreen, setFullscreen] = useState(false)

  const darkSpec = (spec) => ({
    ...spec,
    background: 'transparent',
    config: {
      ...spec.config,
      axis: {
        labelColor: '#8892b0',
        titleColor: '#e4e8f1',
        gridColor: '#1e2844',
        domainColor: '#1e2844',
        tickColor: '#1e2844',
        ...(spec.config?.axis || {}),
      },
      legend: {
        labelColor: '#8892b0',
        titleColor: '#e4e8f1',
        ...(spec.config?.legend || {}),
      },
      title: {
        color: '#e4e8f1',
        ...(spec.config?.title || {}),
      },
      view: {
        stroke: '#1e2844',
        ...(spec.config?.view || {}),
      },
    },
  })

  useEffect(() => {
    if (!containerRef.current || !vegaConfig) return
    vegaEmbed(containerRef.current, darkSpec(vegaConfig), {
      actions: false,
      theme: 'dark',
    }).catch(console.error)
  }, [vegaConfig])

  useEffect(() => {
    if (!fullscreen || !modalRef.current || !vegaConfig) return
    vegaEmbed(modalRef.current, darkSpec({ ...vegaConfig, width: 'container', height: 500 }), {
      actions: false,
      theme: 'dark',
    }).catch(console.error)
  }, [fullscreen, vegaConfig])

  return (
    <>
      <div className="chart-section">
        <div className="chart-header">
          <span className="chart-label">Chart</span>
          <button className="chart-fullscreen-btn" onClick={() => setFullscreen(true)}>
            ⛶ Fullscreen
          </button>
        </div>
        <div className="chart-container" ref={containerRef} />
      </div>

      {fullscreen && (
        <div className="chart-modal-overlay" onClick={() => setFullscreen(false)}>
          <div className="chart-modal-content" onClick={e => e.stopPropagation()}>
            <div className="chart-modal-header">
              <span className="chart-modal-title">Chart View</span>
              <button className="chart-modal-close" onClick={() => setFullscreen(false)}>✕</button>
            </div>
            <div ref={modalRef} style={{ width: '100%' }} />
          </div>
        </div>
      )}
    </>
  )
}
