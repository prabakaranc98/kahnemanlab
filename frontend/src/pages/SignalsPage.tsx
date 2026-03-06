import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api } from '../lib/api'
import { useExperiments } from '../hooks/useExperiments'
import { useSignals } from '../hooks/useTrace'
import { signalColor, domainColor } from '../lib/utils'

const DOMAINS = ['memory', 'reasoning', 'belief', 'causal', 'counterfactual', 'coordination', 'social', 'behavioral']

export default function SignalsPage() {
  const [selectedExp, setSelectedExp] = useState('')
  const [selectedDomain, setSelectedDomain] = useState('')

  const { data: experiments = [] } = useExperiments()
  const { data: signals = [] } = useSignals({
    experiment_id: selectedExp || undefined,
    domain: selectedDomain || undefined,
  })

  const { data: aggregates = [] } = useQuery({
    queryKey: ['signal-aggregate', selectedExp],
    queryFn: () => api.signals.aggregate(selectedExp, 'domain'),
    enabled: !!selectedExp,
  })

  // Group signals by type for summary
  const byType: Record<string, { count: number; avg: number }> = {}
  for (const sig of signals) {
    if (!byType[sig.signal_type]) byType[sig.signal_type] = { count: 0, avg: 0 }
    byType[sig.signal_type].count++
    byType[sig.signal_type].avg += sig.value
  }
  for (const k of Object.keys(byType)) {
    byType[k].avg = byType[k].avg / byType[k].count
  }

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="px-6 py-4 border-b border-klab-border">
        <div className="text-sm font-semibold">Cognitive Signals</div>
        <div className="text-xs text-klab-subtle">{signals.length} signals</div>
      </div>

      {/* Filters */}
      <div className="px-6 py-3 border-b border-klab-border flex gap-3">
        <select
          className="klab-input text-xs w-64"
          value={selectedExp}
          onChange={e => setSelectedExp(e.target.value)}
        >
          <option value="">All experiments</option>
          {experiments.map(e => <option key={e.id} value={e.id}>{e.name}</option>)}
        </select>
        <select
          className="klab-input text-xs w-40"
          value={selectedDomain}
          onChange={e => setSelectedDomain(e.target.value)}
        >
          <option value="">All domains</option>
          {DOMAINS.map(d => <option key={d} value={d}>{d}</option>)}
        </select>
      </div>

      <div className="flex-1 overflow-auto">
        <div className="grid grid-cols-3 gap-0 h-full">
          {/* Domain aggregate bars */}
          <div className="border-r border-klab-border p-4">
            <div className="text-xs text-klab-subtle uppercase tracking-wider mb-3">By Domain</div>
            {(aggregates as Array<{ domain: string; avg_value: number }>).map((agg) => (
              <div key={agg.domain} className="mb-3">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs" style={{ color: domainColor(agg.domain) }}>{agg.domain}</span>
                  <span className={`text-xs font-mono ${signalColor(agg.avg_value)}`}>
                    {agg.avg_value.toFixed(3)}
                  </span>
                </div>
                <div className="h-1.5 bg-klab-muted rounded-full overflow-hidden">
                  <div
                    className="h-full rounded-full transition-all"
                    style={{ width: `${agg.avg_value * 100}%`, backgroundColor: domainColor(agg.domain) }}
                  />
                </div>
              </div>
            ))}
            {aggregates.length === 0 && (
              <div className="text-xs text-klab-subtle">Select an experiment to see aggregates</div>
            )}
          </div>

          {/* Signal type summary */}
          <div className="border-r border-klab-border p-4 overflow-auto">
            <div className="text-xs text-klab-subtle uppercase tracking-wider mb-3">Signal Summary</div>
            <table className="w-full text-xs">
              <thead className="text-klab-subtle">
                <tr>
                  <th className="text-left py-1">Type</th>
                  <th className="text-left py-1">Count</th>
                  <th className="text-left py-1">Avg</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(byType).sort((a, b) => b[1].avg - a[1].avg).map(([type, stats]) => (
                  <tr key={type} className="border-t border-klab-border/50">
                    <td className="py-1.5 text-klab-text pr-2">{type}</td>
                    <td className="py-1.5 text-klab-subtle">{stats.count}</td>
                    <td className={`py-1.5 font-mono font-semibold ${signalColor(stats.avg)}`}>
                      {stats.avg.toFixed(3)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Individual signals */}
          <div className="p-4 overflow-auto">
            <div className="text-xs text-klab-subtle uppercase tracking-wider mb-3">All Signals</div>
            <div className="space-y-1">
              {signals.slice(0, 200).map(sig => (
                <div key={sig.id} className="klab-panel p-2 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="text-klab-text">{sig.signal_type}</span>
                    <span className={`font-mono font-semibold ${signalColor(sig.value)}`}>
                      {sig.value.toFixed(3)}
                    </span>
                  </div>
                  {sig.evidence && (
                    <div className="text-klab-subtle mt-1 truncate">{sig.evidence}</div>
                  )}
                </div>
              ))}
              {signals.length === 0 && (
                <div className="text-xs text-klab-subtle">
                  {selectedExp ? 'No signals yet — run an experiment first' : 'Select an experiment'}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
