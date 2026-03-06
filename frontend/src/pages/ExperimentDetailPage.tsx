import { useParams, useNavigate } from 'react-router-dom'
import { Play, Copy, ArrowLeft } from 'lucide-react'
import { useExperiment, useTriggerRun, useCloneExperiment } from '../hooks/useExperiments'
import { useRuns } from '../hooks/useRuns'
import { formatDate, formatDuration, formatTokens, statusColor } from '../lib/utils'

export default function ExperimentDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { data: experiment, isLoading } = useExperiment(id!)
  const { data: runs = [] } = useRuns(id)
  const triggerRun = useTriggerRun()
  const cloneMut = useCloneExperiment()

  if (isLoading) return <div className="p-6 text-klab-subtle text-xs">Loading...</div>
  if (!experiment) return <div className="p-6 text-klab-red text-xs">Experiment not found</div>

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="px-6 py-4 border-b border-klab-border flex items-center gap-4">
        <button onClick={() => navigate('/experiments')} className="text-klab-subtle hover:text-klab-text">
          <ArrowLeft size={14} />
        </button>
        <div className="flex-1">
          <div className="text-sm font-semibold">{experiment.name}</div>
          <div className="text-xs text-klab-subtle">{experiment.domain} · {experiment.id.slice(0, 8)}</div>
        </div>
        <button
          className="klab-btn-ghost flex items-center gap-1.5 text-xs"
          onClick={() => cloneMut.mutate(id!)}
        >
          <Copy size={12} /> Clone
        </button>
        <button
          className="klab-btn-primary flex items-center gap-1.5"
          onClick={() => triggerRun.mutateAsync({ experimentId: id! }).then(r => navigate(`/runs/${r.id}`))}
          disabled={triggerRun.isPending}
        >
          <Play size={12} />
          {triggerRun.isPending ? 'Starting...' : 'Run'}
        </button>
      </div>

      <div className="flex-1 overflow-auto">
        <div className="grid grid-cols-2 gap-0 h-full">
          {/* Left: Hypothesis + config */}
          <div className="border-r border-klab-border p-6 space-y-6 overflow-auto">
            <section>
              <div className="text-xs text-klab-subtle uppercase tracking-wider mb-2">Hypothesis</div>
              <div className="text-sm text-klab-text leading-relaxed">{experiment.hypothesis}</div>
            </section>

            {experiment.research_questions.length > 0 && (
              <section>
                <div className="text-xs text-klab-subtle uppercase tracking-wider mb-2">Research Questions</div>
                <ul className="space-y-1">
                  {experiment.research_questions.map((q, i) => (
                    <li key={i} className="text-xs text-klab-text flex gap-2">
                      <span className="text-klab-subtle">{i + 1}.</span> {q}
                    </li>
                  ))}
                </ul>
              </section>
            )}

            <section>
              <div className="text-xs text-klab-subtle uppercase tracking-wider mb-2">Agent Config</div>
              <div className="space-y-1.5">
                <div className="flex gap-3 text-xs">
                  <span className="text-klab-subtle w-28">Model</span>
                  <span className="text-klab-text">{experiment.agent_config.model.model_id}</span>
                </div>
                <div className="flex gap-3 text-xs">
                  <span className="text-klab-subtle w-28">Temperature</span>
                  <span className="text-klab-text">{experiment.agent_config.model.temperature}</span>
                </div>
                <div className="flex gap-3 text-xs">
                  <span className="text-klab-subtle w-28">Reasoning</span>
                  <span className={experiment.agent_config.enable_reasoning ? 'text-klab-green' : 'text-klab-subtle'}>
                    {experiment.agent_config.enable_reasoning ? 'enabled' : 'disabled'}
                  </span>
                </div>
                <div className="flex gap-3 text-xs">
                  <span className="text-klab-subtle w-28">Session memory</span>
                  <span className={experiment.agent_config.memory.enable_session_memory ? 'text-klab-green' : 'text-klab-subtle'}>
                    {experiment.agent_config.memory.enable_session_memory ? 'on' : 'off'}
                  </span>
                </div>
              </div>
            </section>

            <section>
              <div className="text-xs text-klab-subtle uppercase tracking-wider mb-2">Dataset ({experiment.dataset.length} items)</div>
              <div className="space-y-2">
                {experiment.dataset.slice(0, 3).map((item, i) => (
                  <div key={i} className="klab-panel p-3 text-xs">
                    <div className="text-klab-subtle mb-1">prompt</div>
                    <div className="text-klab-text">{String(item.prompt || '').slice(0, 120)}</div>
                  </div>
                ))}
              </div>
            </section>
          </div>

          {/* Right: Run history */}
          <div className="p-6 overflow-auto">
            <div className="text-xs text-klab-subtle uppercase tracking-wider mb-3">Run History ({runs.length})</div>
            {runs.length === 0 ? (
              <div className="text-xs text-klab-subtle">No runs yet. Click Run to start.</div>
            ) : (
              <table className="w-full text-xs">
                <thead className="text-klab-subtle">
                  <tr>
                    <th className="text-left py-2">Status</th>
                    <th className="text-left py-2">Duration</th>
                    <th className="text-left py-2">Tokens</th>
                    <th className="text-left py-2">Started</th>
                    <th className="text-left py-2"></th>
                  </tr>
                </thead>
                <tbody>
                  {runs.map((run) => (
                    <tr key={run.id} className="border-t border-klab-border">
                      <td className={`py-2 ${statusColor(run.status)}`}>{run.status}</td>
                      <td className="py-2 text-klab-text">{formatDuration(run.duration_ms)}</td>
                      <td className="py-2 text-klab-text">{formatTokens(run.total_tokens)}</td>
                      <td className="py-2 text-klab-subtle">{formatDate(run.started_at)}</td>
                      <td className="py-2">
                        <div className="flex gap-2">
                          <button
                            className="text-klab-blue hover:underline text-xs"
                            onClick={() => navigate(`/runs/${run.id}`)}
                          >
                            live
                          </button>
                          {run.status === 'completed' && (
                            <button
                              className="text-klab-purple hover:underline text-xs"
                              onClick={() => navigate(`/traces/${run.id}`)}
                            >
                              trace
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
