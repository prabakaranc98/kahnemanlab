import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, BarChart, Bar, Cell
} from 'recharts'
import { useExperiments } from '../hooks/useExperiments'
import { api } from '../lib/api'
import { signalColor, formatDuration, formatTokens, domainColor } from '../lib/utils'

export default function AnalysisPage() {
  const [selectedExp, setSelectedExp] = useState('')
  const [selectedSignal, setSelectedSignal] = useState('recall_accuracy')

  const { data: experiments = [] } = useExperiments()

  const { data: trends = [] } = useQuery({
    queryKey: ['trends', selectedExp],
    queryFn: () => api.analysis.trends(selectedExp),
    enabled: !!selectedExp,
  })

  const { data: matrix = [] } = useQuery({
    queryKey: ['eval-matrix', selectedExp],
    queryFn: () => api.analysis.evalMatrix(selectedExp),
    enabled: !!selectedExp,
  })

  const { data: series = [] } = useQuery({
    queryKey: ['signal-series', selectedExp, selectedSignal],
    queryFn: () => api.signals.series(selectedExp, selectedSignal),
    enabled: !!(selectedExp && selectedSignal),
  })

  const typedTrends = trends as Array<{ run_number: number; duration_ms: number; total_tokens: number; status: string }>
  const typedSeries = series as Array<{ run_id: string; value: number; created_at: string }>

  // Get all signal types from matrix for column headers
  const signalTypes = matrix.length > 0
    ? Object.keys(matrix[0] as Record<string, unknown>).filter(k => k !== 'run_id' && k !== 'created_at')
    : []

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="px-6 py-4 border-b border-klab-border flex items-center gap-4">
        <div className="flex-1">
          <div className="text-sm font-semibold">Analysis</div>
          <div className="text-xs text-klab-subtle">Cross-run signal trends and comparisons</div>
        </div>
        <select
          className="klab-input text-xs w-64"
          value={selectedExp}
          onChange={e => setSelectedExp(e.target.value)}
        >
          <option value="">Select experiment</option>
          {experiments.map(e => <option key={e.id} value={e.id}>{e.name}</option>)}
        </select>
      </div>

      {!selectedExp ? (
        <div className="flex-1 flex items-center justify-center text-klab-subtle text-xs">
          Select an experiment to view analysis
        </div>
      ) : (
        <div className="flex-1 overflow-auto p-6 space-y-8">
          {/* Token / latency trend */}
          <section>
            <div className="text-xs text-klab-subtle uppercase tracking-wider mb-3">Token Usage Across Runs</div>
            {typedTrends.length > 0 ? (
              <ResponsiveContainer width="100%" height={160}>
                <LineChart data={typedTrends}>
                  <CartesianGrid stroke="#1e1e2e" strokeDasharray="3 3" />
                  <XAxis dataKey="run_number" stroke="#6b6b8a" tick={{ fontSize: 10 }} />
                  <YAxis stroke="#6b6b8a" tick={{ fontSize: 10 }} />
                  <Tooltip
                    contentStyle={{ background: '#111118', border: '1px solid #1e1e2e', fontSize: 11 }}
                  />
                  <Line type="monotone" dataKey="total_tokens" stroke="#3b82f6" dot={false} strokeWidth={1.5} name="Tokens" />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="text-xs text-klab-subtle">No runs yet</div>
            )}
          </section>

          {/* Signal series */}
          <section>
            <div className="flex items-center gap-3 mb-3">
              <div className="text-xs text-klab-subtle uppercase tracking-wider">Signal Trend</div>
              <select
                className="klab-input text-xs w-48"
                value={selectedSignal}
                onChange={e => setSelectedSignal(e.target.value)}
              >
                {['recall_accuracy','chain_depth','backtracking_count','confidence_score','causal_attribution','counterfactual_generated','uncertainty_expressed','self_correction','tool_retry'].map(s => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </select>
            </div>
            {typedSeries.length > 0 ? (
              <ResponsiveContainer width="100%" height={140}>
                <LineChart data={typedSeries.map((s, i) => ({ run: i + 1, value: s.value }))}>
                  <CartesianGrid stroke="#1e1e2e" strokeDasharray="3 3" />
                  <XAxis dataKey="run" stroke="#6b6b8a" tick={{ fontSize: 10 }} />
                  <YAxis domain={[0, 1]} stroke="#6b6b8a" tick={{ fontSize: 10 }} />
                  <Tooltip
                    contentStyle={{ background: '#111118', border: '1px solid #1e1e2e', fontSize: 11 }}
                  />
                  <Line type="monotone" dataKey="value" stroke="#a855f7" dot={{ r: 3, fill: '#a855f7' }} strokeWidth={1.5} />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="text-xs text-klab-subtle">No signal data for this type</div>
            )}
          </section>

          {/* Eval matrix */}
          <section>
            <div className="text-xs text-klab-subtle uppercase tracking-wider mb-3">Signal Matrix (Runs × Types)</div>
            {matrix.length === 0 ? (
              <div className="text-xs text-klab-subtle">No completed runs with signals yet</div>
            ) : (
              <div className="overflow-x-auto">
                <table className="text-xs border-collapse">
                  <thead>
                    <tr>
                      <th className="text-left py-2 pr-4 text-klab-subtle font-medium">Run</th>
                      {signalTypes.map(st => (
                        <th key={st} className="py-2 px-2 text-klab-subtle font-medium text-center" style={{ minWidth: 80 }}>
                          {st.replace(/_/g, '_\u200B')}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {(matrix as Array<Record<string, unknown>>).map((row, i) => (
                      <tr key={i} className="border-t border-klab-border">
                        <td className="py-2 pr-4 text-klab-subtle font-mono">
                          {String(row.run_id || '').slice(0, 8)}
                        </td>
                        {signalTypes.map(st => {
                          const v = typeof row[st] === 'number' ? (row[st] as number) : null
                          return (
                            <td key={st} className="py-2 px-2 text-center">
                              {v !== null ? (
                                <span
                                  className={`font-mono font-semibold ${signalColor(v)}`}
                                >
                                  {v.toFixed(2)}
                                </span>
                              ) : (
                                <span className="text-klab-subtle">—</span>
                              )}
                            </td>
                          )
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </div>
      )}
    </div>
  )
}
