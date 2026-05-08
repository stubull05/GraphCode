import { useEffect, useRef, useCallback } from 'react'
import { useGraphStore } from '../store/graphStore'
import { runLayout } from '../utils/layout3d'

const POLL_INTERVAL = 7000

function graphKey(nodes, edges) {
  return nodes.length + '|' + edges.length
}

export function useGraphData() {
  const setGraph     = useGraphStore(s => s.setGraph)
  const setPositions = useGraphStore(s => s.setPositions)
  const setProjects  = useGraphStore(s => s.setProjects)
  const projectId    = useGraphStore(s => s.projectId)
  const lastKey      = useRef(null)
  const timerRef     = useRef(null)
  const workerRef    = useRef(null)  // track active layout so we don't double-run

  const fetchGraph = useCallback(async () => {
    try {
      const url = projectId
        ? `/graph?project_id=${encodeURIComponent(projectId)}`
        : '/graph/full'
      const res = await fetch(url)
      if (!res.ok) return
      const data = await res.json()

      const key = graphKey(data.nodes, data.edges)
      if (key === lastKey.current) return
      lastKey.current = key
      setGraph(data.nodes, data.edges)

      if (workerRef.current) return   // layout already in flight for this data
      workerRef.current = true

      runLayout(
        data.nodes,
        data.edges,
        (interim) => setPositions(interim),   // render each batch as it arrives
      ).then(final => {
        setPositions(final)
        workerRef.current = false
      }).catch(() => {
        workerRef.current = false
      })
    } catch {
      // backend unavailable — keep last frame
    }
  }, [projectId, setGraph, setPositions])

  const fetchProjects = useCallback(async () => {
    try {
      const res = await fetch('/projects')
      if (!res.ok) return
      const data = await res.json()
      setProjects(data.projects || [])
    } catch { /* ignore */ }
  }, [setProjects])

  useEffect(() => {
    lastKey.current = null
    workerRef.current = false
    fetchGraph()
    timerRef.current = setInterval(fetchGraph, POLL_INTERVAL)
    return () => clearInterval(timerRef.current)
  }, [fetchGraph])

  useEffect(() => {
    fetchProjects()
  }, [fetchProjects])
}
