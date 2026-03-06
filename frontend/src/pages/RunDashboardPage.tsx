import { useParams } from 'react-router-dom'
import { useRun, useRunStream } from '../hooks/useRuns'
import { formatDuration, formatTokens, statusColor } from '../lib/utils'
import { useRuns } from '../hooks/useRuns'

function EventTypeBadge({ type }: { type: string }) {
  const colors: Record<string, string> = {
    RunStartedEvent: 'text-klab-green',
    RunCompletedEvent: 'text-klab-green',
    RunFailedEvent: 'text-klab-red',
    ToolCallStartedEvent: 'text-klab-amber',
    ToolCallCompletedEvent: 'text-klab-amber',
    ReasoningStepEvent: 'text-klab-purple',
    ReasoningStartedEvent: 'text-klab-purple',
    ReasoningCompletedEvent: 'text-klab-purple',
    MemoryUpdateStartedEvent: 'text-klab-cyan',
    MemoryUpdateCompletedEvent: 'text-klab-cyan',
  }
  return (
    <span className={`${colors[type] || 'text-klab-subtle'} font-medium`}>
      {type.replace('Event', '')}
    </span>
  )
}

function RunList() {
  const { data: runs = [] } = useRuns()
  const params = useParams<{ runId: string }>()
  const runId = params.runId

  return (
    <div className="w-64 border-r border-klab-border flex flex-col bg-klab-surface">
      <div className="px-4 py-3 border-b border-klab-border text-xs font-semibold text-klab-subtle uppercase tracking-wider">
        Recent Runs
      </div>
      <div className="flex-1 overflow-auto">
        {runs.slice(0, 50).map(run => (
          <a
            key={run.id}
            href={`/runs/${run.id}`}
            className={`block px-4 py-3 border-b border-klab-border text-xs hover:bg-klab-muted/30 transition-colors ${run.id === runId ? 'bg-klab-muted/50' : ''}`}
          >
            <div className={`${statusColor(run.status)} font-medium`}>{run.status}</div>
            <div className="text-klab-subtle truncate">{run.id.slice(0, 12)}...</div>
            <div className="text-klab-subtle">{formatDuration(run.duration_ms)}</div>
          </a>
        ))}
      </div>
    </div>
  )
}

export default function RunDashboardPage() {
  const { runId } = useParams<{ runId: string }>()
  const { data: run } = useRun(runId || '')
  const { events } = useRunStream(
    run?.status === 'running' || run?.status === 'pending' ? (runId || null) : null
  )

  if (!runId) {
    return (
      <div className="flex h-full">
        <RunList />
        <div className="flex-1 flex items-center justify-center text-klab-subtle text-xs">
          Select a run from the list
        </div>
      </div>
    )
  }

  return (
    <div className="flex h-full">
      <RunList />

      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="px-6 py-4 border-b border-klab-border">
          <div className="text-xs font-semibold text-klab-subtle uppercase tracking-wider mb-1">Run</div>
          <div className="font-mono text-xs text-klab-subtle">{runId}</div>
        </div>

        <div className="flex-1 flex overflow-hidden">
          {/* Event feed — left 60% */}
          <div className="flex-1 flex flex-col border-r border-klab-border overflow-hidden">
            <div className="px-4 py-2 border-b border-klab-border text-xs text-klab-subtle">
              Event Stream {events.length > 0 && `(${events.length})`}
            </div>
            <div className="flex-1 overflow-auto p-2 space-y-0.5 font-mono">
              {events.length === 0 ? (
                <div className="text-klab-subtle text-xs p-4">
                  {run?.status === 'running' || run?.status === 'pending'
                    ? 'Waiting for events...'
                    : 'No live events. Check trace viewer for completed runs.'}
                </div>
              ) : (
                events.map((evt, i) => (
                  <div key={i} className="flex gap-2 text-xs py-0.5 px-2 hover:bg-klab-muted/20">
                    <span className="text-klab-subtle w-6 flex-shrink-0">{i}</span>
                    <EventTypeBadge type={String(evt.__type || 'Unknown')} />
                    {evt.content != null && (
                      <span className="text-klab-subtle truncate max-w-xs">
                        {String(evt.content as string | number).slice(0, 80)}
                      </span>
                    )}
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Metrics — right 40% */}
          <div className="w-72 flex-shrink-0 p-4 space-y-4">
            <div>
              <div className="text-xs text-klab-subtle uppercase tracking-wider mb-2">Status</div>
              <div className={`text-sm font-semibold ${run ? statusColor(run.status) : 'text-klab-subtle'}`}>
                {run?.status || '—'}
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              {[
                { label: 'Total Tokens', value: formatTokens(run?.total_tokens) },
                { label: 'Input', value: formatTokens(run?.input_tokens) },
                { label: 'Output', value: formatTokens(run?.output_tokens) },
                { label: 'Duration', value: formatDuration(run?.duration_ms) },
              ].map(({ label, value }) => (
                <div key={label} className="klab-panel p-3">
                  <div className="text-xs text-klab-subtle mb-1">{label}</div>
                  <div className="text-sm font-semibold text-klab-text">{value}</div>
                </div>
              ))}
            </div>

            <div>
              <div className="text-xs text-klab-subtle uppercase tracking-wider mb-2">Live Events</div>
              <div className="text-sm font-semibold text-klab-text">{events.length}</div>
              <div className="text-xs text-klab-subtle mt-1">
                {events.filter(e => e.__type?.toString().includes('Tool')).length} tool calls
              </div>
              <div className="text-xs text-klab-subtle">
                {events.filter(e => e.__type?.toString().includes('Reasoning')).length} reasoning events
              </div>
            </div>

            {run?.status === 'completed' && (
              <a
                href={`/traces/${runId}`}
                className="klab-btn-primary block text-center text-xs"
              >
                View Full Trace →
              </a>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
