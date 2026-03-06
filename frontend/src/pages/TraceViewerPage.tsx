import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { useTrace, useSignals } from '../hooks/useTrace'
import { formatDuration, signalColor } from '../lib/utils'

type Tab = 'memory' | 'reasoning' | 'tools' | 'behavior' | 'signals' | 'raw'

export default function TraceViewerPage() {
  const { runId } = useParams<{ runId: string }>()
  const [tab, setTab] = useState<Tab>('reasoning')
  const { data: trace, isLoading } = useTrace(runId!)
  const { data: signals = [] } = useSignals({ run_id: runId })

  if (isLoading) return <div className="p-6 text-xs text-klab-subtle">Loading trace...</div>
  if (!trace) return <div className="p-6 text-xs text-klab-red">No trace found for this run.</div>

  const TABS: { id: Tab; label: string; count?: number }[] = [
    { id: 'reasoning', label: 'Reasoning', count: trace.reasoning_steps.length },
    { id: 'memory', label: 'Memory', count: trace.memory_snapshots.length },
    { id: 'tools', label: 'Tools', count: trace.tool_interactions.length },
    { id: 'behavior', label: 'Behavior', count: trace.behavioral_observations.length },
    { id: 'signals', label: 'Signals', count: signals.length },
    { id: 'raw', label: 'Raw Events', count: trace.raw_events.length },
  ]

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="px-6 py-3 border-b border-klab-border">
        <div className="text-xs font-semibold">Trace Viewer</div>
        <div className="text-xs text-klab-subtle font-mono">{runId}</div>
        <div className="flex gap-4 mt-2 text-xs text-klab-subtle">
          <span>{trace.total_steps} steps</span>
          <span>{trace.total_tool_calls} tool calls</span>
          <span>{trace.peak_context_tokens.toLocaleString()} peak tokens</span>
        </div>
      </div>

      {/* Tab bar */}
      <div className="flex border-b border-klab-border">
        {TABS.map(t => (
          <button
            key={t.id}
            onClick={() => setTab(t.id)}
            className={`px-4 py-2 text-xs border-b-2 transition-colors ${
              tab === t.id
                ? 'border-klab-blue text-klab-text'
                : 'border-transparent text-klab-subtle hover:text-klab-text'
            }`}
          >
            {t.label}
            {t.count !== undefined && t.count > 0 && (
              <span className="ml-1.5 text-klab-subtle">({t.count})</span>
            )}
          </button>
        ))}
      </div>

      {/* Content */}
      <div className="flex-1 overflow-auto p-4">
        {tab === 'reasoning' && (
          <div className="space-y-3 max-w-3xl">
            {trace.reasoning_steps.length === 0 ? (
              <div className="text-xs text-klab-subtle">No reasoning steps (enable_reasoning may be off)</div>
            ) : trace.reasoning_steps.map((step, i) => (
              <div key={i} className="klab-panel p-4">
                <div className="flex items-center gap-3 mb-2">
                  <span className="text-xs text-klab-subtle w-6">{i + 1}</span>
                  {step.title && <span className="text-xs font-semibold text-klab-purple">{step.title}</span>}
                  {step.duration_ms && <span className="text-xs text-klab-subtle">{formatDuration(step.duration_ms)}</span>}
                </div>
                <div className="text-xs text-klab-text leading-relaxed whitespace-pre-wrap">{step.content}</div>
              </div>
            ))}
          </div>
        )}

        {tab === 'memory' && (
          <div className="space-y-3">
            {['working', 'episodic', 'semantic', 'reflective'].map(mtype => {
              const snaps = trace.memory_snapshots.filter(s => s.memory_type === mtype)
              return (
                <div key={mtype}>
                  <div className="text-xs text-klab-subtle uppercase tracking-wider mb-2">{mtype} Memory ({snaps.length})</div>
                  {snaps.map((snap, i) => (
                    <div key={i} className="klab-panel p-3 mb-2">
                      <div className="flex gap-3 mb-1 text-xs text-klab-subtle">
                        <span>step {snap.step_index}</span>
                        {snap.token_count && <span>{snap.token_count.toLocaleString()} tokens</span>}
                      </div>
                      <div className="text-xs text-klab-text font-mono overflow-x-auto">
                        {typeof snap.content === 'string'
                          ? snap.content.slice(0, 300)
                          : JSON.stringify(snap.content).slice(0, 300)}
                      </div>
                    </div>
                  ))}
                  {snaps.length === 0 && <div className="text-xs text-klab-subtle">None captured</div>}
                </div>
              )
            })}
          </div>
        )}

        {tab === 'tools' && (
          <div>
            {trace.tool_interactions.length === 0 ? (
              <div className="text-xs text-klab-subtle">No tool calls in this run</div>
            ) : (
              <table className="w-full text-xs">
                <thead className="text-klab-subtle border-b border-klab-border">
                  <tr>
                    <th className="text-left py-2 pr-4">#</th>
                    <th className="text-left py-2 pr-4">Tool</th>
                    <th className="text-left py-2 pr-4">Input</th>
                    <th className="text-left py-2 pr-4">Output</th>
                    <th className="text-left py-2 pr-4">Duration</th>
                    <th className="text-left py-2">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {trace.tool_interactions.map((t, i) => (
                    <tr key={i} className="border-b border-klab-border">
                      <td className="py-2 pr-4 text-klab-subtle">{i}</td>
                      <td className="py-2 pr-4 font-semibold text-klab-amber">{t.tool_name}</td>
                      <td className="py-2 pr-4 text-klab-subtle max-w-xs truncate font-mono">
                        {JSON.stringify(t.input_args).slice(0, 60)}
                      </td>
                      <td className="py-2 pr-4 text-klab-subtle max-w-xs truncate font-mono">
                        {JSON.stringify(t.output).slice(0, 60)}
                      </td>
                      <td className="py-2 pr-4">{formatDuration(t.duration_ms)}</td>
                      <td className="py-2">
                        <span className={t.success ? 'text-klab-green' : 'text-klab-red'}>
                          {t.success ? 'ok' : 'err'}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        )}

        {tab === 'behavior' && (
          <div className="space-y-3 max-w-2xl">
            {trace.behavioral_observations.length === 0 ? (
              <div className="text-xs text-klab-subtle">No behavioral observations detected</div>
            ) : trace.behavioral_observations.map((obs, i) => (
              <div key={i} className="klab-panel p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-semibold text-klab-amber">{obs.observation_type}</span>
                  <div className="flex items-center gap-2">
                    <div className="w-24 h-1.5 bg-klab-muted rounded-full overflow-hidden">
                      <div
                        className="h-full bg-klab-amber rounded-full"
                        style={{ width: `${obs.signal_strength * 100}%` }}
                      />
                    </div>
                    <span className="text-xs text-klab-subtle">{(obs.signal_strength * 100).toFixed(0)}%</span>
                  </div>
                </div>
                <div className="text-xs text-klab-text mb-1">{obs.description}</div>
                {obs.evidence && (
                  <div className="text-xs text-klab-subtle font-mono">{obs.evidence.slice(0, 150)}</div>
                )}
              </div>
            ))}
          </div>
        )}

        {tab === 'signals' && (
          <div>
            <table className="w-full text-xs">
              <thead className="text-klab-subtle border-b border-klab-border">
                <tr>
                  <th className="text-left py-2 pr-4">Domain</th>
                  <th className="text-left py-2 pr-4">Signal Type</th>
                  <th className="text-left py-2 pr-4">Value</th>
                  <th className="text-left py-2 pr-4">Confidence</th>
                  <th className="text-left py-2">Evidence</th>
                </tr>
              </thead>
              <tbody>
                {signals.map((sig) => (
                  <tr key={sig.id} className="border-b border-klab-border">
                    <td className="py-2 pr-4 text-klab-subtle">{sig.domain}</td>
                    <td className="py-2 pr-4 font-medium text-klab-text">{sig.signal_type}</td>
                    <td className={`py-2 pr-4 font-mono font-semibold ${signalColor(sig.value)}`}>
                      {sig.value.toFixed(3)}
                    </td>
                    <td className="py-2 pr-4 text-klab-subtle">{(sig.confidence * 100).toFixed(0)}%</td>
                    <td className="py-2 text-klab-subtle truncate max-w-xs">{sig.evidence}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {tab === 'raw' && (
          <div className="space-y-1 font-mono">
            {trace.raw_events.slice(0, 200).map((evt, i) => (
              <div key={i} className="text-xs border border-klab-border p-2 hover:bg-klab-muted/20">
                <span className="text-klab-subtle mr-2">{i}</span>
                <span className="text-klab-blue">{String((evt as Record<string, unknown>).__type || 'unknown')}</span>
                <span className="text-klab-subtle ml-2">
                  {JSON.stringify(evt).slice(0, 120)}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
