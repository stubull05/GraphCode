import { useGraphStore } from './store/graphStore'
import { useGraphData } from './hooks/useGraphData'
import GraphScene from './components/GraphScene'
import HUD from './components/HUD'

function LoadingOverlay() {
  const nodeCount = useGraphStore(s => s.nodes.length)
  const positions = useGraphStore(s => s.positions)
  const posCount  = Object.keys(positions).length

  if (nodeCount === 0) {
    return (
      <div style={{
        position: 'absolute', inset: 0, display: 'flex',
        alignItems: 'center', justifyContent: 'center',
        background: '#050510', color: '#4488ff',
        fontFamily: 'monospace', fontSize: 16, flexDirection: 'column', gap: 12,
      }}>
        <div style={{ fontSize: 28, letterSpacing: 4 }}>CODE GRAPH</div>
        <div style={{ color: '#446', fontSize: 13 }}>connecting to backend…</div>
      </div>
    )
  }

  const pct = nodeCount > 0 ? Math.round((posCount / nodeCount) * 100) : 0

  if (posCount === 0) {
    return (
      <div style={{
        position: 'absolute', inset: 0, display: 'flex',
        alignItems: 'center', justifyContent: 'center',
        background: '#050510', color: '#4488ff',
        fontFamily: 'monospace', fontSize: 14, flexDirection: 'column', gap: 8,
      }}>
        <div>Computing layout…</div>
        <div style={{ color: '#446', fontSize: 12 }}>{nodeCount.toLocaleString()} nodes</div>
      </div>
    )
  }

  return null
}

export default function App() {
  useGraphData()

  const selectNode = useGraphStore(s => s.selectNode)
  const clearSelect = useGraphStore(s => s.clearSelection)

  return (
    <div style={{ width: '100vw', height: '100vh', position: 'relative', background: '#050510' }}>
      <GraphScene onNodeClick={selectNode} />
      <HUD />
      <LoadingOverlay />
    </div>
  )
}
