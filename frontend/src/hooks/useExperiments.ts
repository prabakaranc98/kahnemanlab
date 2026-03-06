import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../lib/api'
import type { ExperimentCreate } from '../lib/types'

export function useExperiments(params?: { domain?: string; tag?: string }) {
  return useQuery({
    queryKey: ['experiments', params],
    queryFn: () => api.experiments.list(params),
  })
}

export function useExperiment(id: string) {
  return useQuery({
    queryKey: ['experiments', id],
    queryFn: () => api.experiments.get(id),
    enabled: !!id,
  })
}

export function useCreateExperiment() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (data: ExperimentCreate) => api.experiments.create(data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['experiments'] }),
  })
}

export function useDeleteExperiment() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => api.experiments.delete(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['experiments'] }),
  })
}

export function useCloneExperiment() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => api.experiments.clone(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['experiments'] }),
  })
}

export function useTriggerRun() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: ({ experimentId, datasetIndex = 0 }: { experimentId: string; datasetIndex?: number }) =>
      api.experiments.triggerRun(experimentId, datasetIndex),
    onSuccess: (_data, vars) => {
      qc.invalidateQueries({ queryKey: ['runs', vars.experimentId] })
      qc.invalidateQueries({ queryKey: ['runs'] })
    },
  })
}
