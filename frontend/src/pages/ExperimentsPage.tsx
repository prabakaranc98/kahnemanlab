import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Plus, Play, Copy, Trash2, ChevronRight } from 'lucide-react'
import { useExperiments, useCreateExperiment, useDeleteExperiment, useCloneExperiment, useTriggerRun } from '../hooks/useExperiments'
import { formatDate, statusColor, cn } from '../lib/utils'
import type { ExperimentCreate, ResearchDomain } from '../lib/types'

const DOMAIN_COLORS: Record<string, string> = {
  memory: 'text-klab-blue border-klab-blue/30 bg-klab-blue/10',
  reasoning: 'text-klab-purple border-klab-purple/30 bg-klab-purple/10',
  belief: 'text-klab-cyan border-klab-cyan/30 bg-klab-cyan/10',
  causal: 'text-klab-amber border-klab-amber/30 bg-klab-amber/10',
  counterfactual: 'text-pink-400 border-pink-400/30 bg-pink-400/10',
  coordination: 'text-klab-green border-klab-green/30 bg-klab-green/10',
  social: 'text-orange-400 border-orange-400/30 bg-orange-400/10',
  behavioral: 'text-klab-subtle border-klab-subtle/30 bg-klab-subtle/10',
}

const DEFAULT_CREATE: ExperimentCreate = {
  name: '',
  hypothesis: '',
  research_questions: [''],
  domain: 'memory',
  agent_config: {
    model: { provider: 'openrouter', model_id: 'anthropic/claude-3-5-sonnet', temperature: 0.7 },
    memory: { enable_session_memory: true, enable_agent_memory: false, enable_user_memories: false, num_history_runs: 3, enable_session_summaries: false },
    enable_reasoning: false,
    enabled_tools: [],
  },
  dataset: [{ prompt: '', expected: '' }],
  evaluation_criteria: { dimensions: ['memory_recall', 'reasoning_quality'], use_llm_judge: false },
  trace_signals: ['reasoning_steps', 'tool_interactions', 'behavioral_observations'],
  tags: [],
}

export default function ExperimentsPage() {
  const navigate = useNavigate()
  const { data: experiments = [], isLoading } = useExperiments()
  const createMut = useCreateExperiment()
  const deleteMut = useDeleteExperiment()
  const cloneMut = useCloneExperiment()
  const triggerRun = useTriggerRun()
  const [showCreate, setShowCreate] = useState(false)
  const [form, setForm] = useState<ExperimentCreate>(DEFAULT_CREATE)

  const handleCreate = async () => {
    const exp = await createMut.mutateAsync(form)
    setShowCreate(false)
    setForm(DEFAULT_CREATE)
    navigate(`/experiments/${exp.id}`)
  }

  if (isLoading) {
    return <div className="p-6 text-klab-subtle text-xs">Loading experiments...</div>
  }

  return (
    <div className="flex h-full">
      {/* Main list */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-klab-border">
          <div>
            <div className="text-sm font-semibold">Experiments</div>
            <div className="text-xs text-klab-subtle">{experiments.length} experiments</div>
          </div>
          <button className="klab-btn-primary flex items-center gap-1.5" onClick={() => setShowCreate(true)}>
            <Plus size={12} />
            New Experiment
          </button>
        </div>

        {/* Table */}
        {experiments.length === 0 ? (
          <div className="flex-1 flex items-center justify-center">
            <div className="text-center">
              <div className="text-klab-subtle text-sm mb-2">No experiments yet</div>
              <div className="text-klab-subtle text-xs">Create your first experiment to begin</div>
            </div>
          </div>
        ) : (
          <div className="flex-1 overflow-auto">
            <table className="w-full text-xs">
              <thead className="sticky top-0 bg-klab-surface border-b border-klab-border">
                <tr className="text-klab-subtle">
                  <th className="text-left px-4 py-3 font-medium">Name</th>
                  <th className="text-left px-4 py-3 font-medium">Domain</th>
                  <th className="text-left px-4 py-3 font-medium">Hypothesis</th>
                  <th className="text-left px-4 py-3 font-medium">Created</th>
                  <th className="text-left px-4 py-3 font-medium">Actions</th>
                </tr>
              </thead>
              <tbody>
                {experiments.map((exp) => (
                  <tr
                    key={exp.id}
                    className="border-b border-klab-border hover:bg-klab-muted/30 cursor-pointer transition-colors"
                    onClick={() => navigate(`/experiments/${exp.id}`)}
                  >
                    <td className="px-4 py-3 font-medium text-klab-text">{exp.name}</td>
                    <td className="px-4 py-3">
                      <span className={cn('klab-badge border', DOMAIN_COLORS[exp.domain] || 'text-klab-subtle')}>
                        {exp.domain}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-klab-subtle max-w-xs truncate">{exp.hypothesis}</td>
                    <td className="px-4 py-3 text-klab-subtle">{formatDate(exp.created_at)}</td>
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-1" onClick={e => e.stopPropagation()}>
                        <button
                          className="p-1 text-klab-subtle hover:text-klab-green transition-colors"
                          title="Run"
                          onClick={() => triggerRun.mutateAsync({ experimentId: exp.id }).then(r => navigate(`/runs/${r.id}`))}
                        >
                          <Play size={12} />
                        </button>
                        <button
                          className="p-1 text-klab-subtle hover:text-klab-blue transition-colors"
                          title="Clone"
                          onClick={() => cloneMut.mutate(exp.id)}
                        >
                          <Copy size={12} />
                        </button>
                        <button
                          className="p-1 text-klab-subtle hover:text-klab-red transition-colors"
                          title="Delete"
                          onClick={() => {
                            if (confirm(`Delete "${exp.name}"?`)) deleteMut.mutate(exp.id)
                          }}
                        >
                          <Trash2 size={12} />
                        </button>
                        <ChevronRight size={12} className="text-klab-subtle ml-1" />
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Create drawer */}
      {showCreate && (
        <div className="w-96 border-l border-klab-border bg-klab-surface flex flex-col">
          <div className="flex items-center justify-between px-4 py-3 border-b border-klab-border">
            <span className="text-xs font-semibold">New Experiment</span>
            <button className="text-klab-subtle hover:text-klab-text text-xs" onClick={() => setShowCreate(false)}>✕</button>
          </div>
          <div className="flex-1 overflow-auto p-4 space-y-3">
            <div>
              <label className="block text-xs text-klab-subtle mb-1">Name</label>
              <input
                className="klab-input w-full"
                value={form.name}
                onChange={e => setForm({ ...form, name: e.target.value })}
                placeholder="Memory recall baseline"
              />
            </div>
            <div>
              <label className="block text-xs text-klab-subtle mb-1">Hypothesis</label>
              <textarea
                className="klab-input w-full h-20 resize-none"
                value={form.hypothesis}
                onChange={e => setForm({ ...form, hypothesis: e.target.value })}
                placeholder="Agents with episodic memory enabled will show higher recall accuracy..."
              />
            </div>
            <div>
              <label className="block text-xs text-klab-subtle mb-1">Domain</label>
              <select
                className="klab-input w-full"
                value={form.domain}
                onChange={e => setForm({ ...form, domain: e.target.value as ResearchDomain })}
              >
                {['memory','reasoning','belief','causal','counterfactual','coordination','social','tool_use','feedback_adaptation'].map(d => (
                  <option key={d} value={d}>{d}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs text-klab-subtle mb-1">Model</label>
              <input
                className="klab-input w-full"
                value={form.agent_config.model.model_id}
                onChange={e => setForm({ ...form, agent_config: { ...form.agent_config, model: { ...form.agent_config.model, model_id: e.target.value } } })}
                placeholder="anthropic/claude-3-5-sonnet"
              />
            </div>
            <div>
              <label className="block text-xs text-klab-subtle mb-1">Task Prompt</label>
              <textarea
                className="klab-input w-full h-20 resize-none"
                value={String(form.dataset[0]?.prompt || '')}
                onChange={e => setForm({ ...form, dataset: [{ ...form.dataset[0], prompt: e.target.value }] })}
                placeholder="The task prompt for the agent..."
              />
            </div>
            <div>
              <label className="block text-xs text-klab-subtle mb-1">Expected Output (for eval)</label>
              <textarea
                className="klab-input w-full h-16 resize-none"
                value={String(form.dataset[0]?.expected || '')}
                onChange={e => setForm({ ...form, dataset: [{ ...form.dataset[0], expected: e.target.value }] })}
                placeholder="Expected facts or answer..."
              />
            </div>
            <div className="flex items-center gap-2">
              <input
                type="checkbox"
                id="reasoning"
                checked={form.agent_config.enable_reasoning}
                onChange={e => setForm({ ...form, agent_config: { ...form.agent_config, enable_reasoning: e.target.checked } })}
              />
              <label htmlFor="reasoning" className="text-xs text-klab-subtle">Enable reasoning</label>
            </div>
          </div>
          <div className="px-4 py-3 border-t border-klab-border flex gap-2">
            <button className="klab-btn-ghost flex-1" onClick={() => setShowCreate(false)}>Cancel</button>
            <button
              className="klab-btn-primary flex-1"
              onClick={handleCreate}
              disabled={!form.name || !form.hypothesis || createMut.isPending}
            >
              {createMut.isPending ? 'Creating...' : 'Create'}
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
