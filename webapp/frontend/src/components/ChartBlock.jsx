import React, { useRef, useEffect } from 'react'
import vegaEmbed from 'vega-embed'

export default function ChartBlock({ vegaConfig }) {
  const containerRef = useRef(null)

  useEffect(() => {
    if (!containerRef.current || !vegaConfig) return

    const spec = {
      ...vegaConfig,
      background: '#1e293b',
      config: {
        ...vegaConfig.config,
        axis: {
          labelColor: '#94a3b8',
          titleColor: '#e2e8f0',
          gridColor: '#334155',
          domainColor: '#334155',
          tickColor: '#334155',
          ...(vegaConfig.config?.axis || {}),
        },
        legend: {
          labelColor: '#94a3b8',
          titleColor: '#e2e8f0',
          ...(vegaConfig.config?.legend || {}),
        },
        title: {
          color: '#e2e8f0',
          ...(vegaConfig.config?.title || {}),
        },
        view: {
          stroke: '#334155',
          ...(vegaConfig.config?.view || {}),
        },
      },
    }

    vegaEmbed(containerRef.current, spec, {
      actions: false,
      theme: 'dark',
    }).catch(console.error)
  }, [vegaConfig])

  return <div className="chart-container" ref={containerRef} />
}
