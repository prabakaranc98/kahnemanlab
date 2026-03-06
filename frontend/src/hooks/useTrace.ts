import { useQuery } from '@tanstack/react-query'
import { api } from '../lib/api'

export function useTrace(runId: string) {
  return useQuery({
    queryKey: ['trace', runId],
    queryFn: () => api.traces.get(runId),
    enabled: !!runId,
  })
}

export function useSignals(params: { run_id?: string; experiment_id?: string; domain?: string }) {
  return useQuery({
    queryKey: ['signals', params],
    queryFn: () => api.signals.list(params),
    enabled: !!(params.run_id || params.experiment_id),
  })
}

export function useSignalSeries(experimentId: string, signalType: string) {
  return useQuery({
    queryKey: ['signal-series', experimentId, signalType],
    queryFn: () => api.signals.series(experimentId, signalType),
    enabled: !!(experimentId && signalType),
  })
}
