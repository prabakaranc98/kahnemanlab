import { useEffect, useRef, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api, createRunEventSource } from '../lib/api'

export function useRuns(experimentId?: string) {
  return useQuery({
    queryKey: ['runs', experimentId],
    queryFn: () => api.runs.list(experimentId ? { experiment_id: experimentId } : {}),
    refetchInterval: (data) => {
      // Keep polling while any run is active
      const hasActive = data?.state?.data?.some(r => r.status === 'running' || r.status === 'pending')
      return hasActive ? 3000 : false
    },
  })
}

export function useRun(runId: string) {
  return useQuery({
    queryKey: ['run', runId],
    queryFn: () => api.runs.get(runId),
    enabled: !!runId,
    refetchInterval: (data) =>
      data?.state?.data?.status === 'running' || data?.state?.data?.status === 'pending' ? 2000 : false,
  })
}

export interface LiveEvent {
  __type: string
  [key: string]: unknown
}

export function useRunStream(runId: string | null) {
  const [events, setEvents] = useState<LiveEvent[]>([])
  const [done, setDone] = useState(false)
  const esRef = useRef<EventSource | null>(null)

  useEffect(() => {
    if (!runId) return
    setEvents([])
    setDone(false)

    const es = createRunEventSource(runId)
    esRef.current = es

    es.onmessage = (e) => {
      try {
        const data = JSON.parse(e.data) as LiveEvent
        if (data.__type === 'RunStreamComplete') {
          setDone(true)
          es.close()
          return
        }
        setEvents(prev => [...prev.slice(-499), data])
      } catch {}
    }

    es.onerror = () => {
      setDone(true)
      es.close()
    }

    return () => {
      es.close()
    }
  }, [runId])

  return { events, done }
}
