import { useGraphStore } from '../store/graphStore'

const EDGE_TYPES = ['calls', 'imports', 'includes', 'uses']

const TYPE_COLOR = {
  function:  '#4488ff',
  class:     '#aa44ff',
  struct:    '#cc66ff',
  interface: '#8844cc',
  enum:      '#44ffaa',
  file:      '#44ff88',
  table:     '#22cc66',
  view:      '#33ddaa',
}

const EDGE_COLOR = {
  calls:    '#00e5ff',
  imports:  '#ff9500',
  includes: '#ffee00',
  uses:     '#88ff44',
}

const s = {
  root: {
    position: 'absolute', inset: 0, pointerEvents: 'none',
    fontFamily: 'monospace', color: '#ccd',
  },
  panel: {
    background: 'rgba(5,5,20,0.82)',
    border: '1px solid rgba(100,140,255,0.25)',
    borderRadius: 8,
    padding: '12px 16px',
    backdropFilter: 'blur(6px)',
    pointerEvents: 'all',
  },
  topLeft: {
    position: 'absolute', top: 16, left: 16, width: 220,
    display: 'flex', flexDirection: 'column', gap: 10,
  },
  topRight: {
    position: 'absolute', top: 16, right: 16, width: 260,
  },
  bottomLeft: {
    position: 'absolute', bottom: 16, left: 16, width: 220,
  },
  tooltip: {
    position: 'absolute', bottom: 16, right: 16, width: 280,
  },
  label: { fontSize: 11, color: '#778', marginBottom: 4, textTransform: 'uppercase', letterSpacing: 1 },
  select: {
    width: '100%', background: '#0a0a1e', color: '#ccd',
    border: '1px solid #334', borderRadius: 4, padding: '4px 6px',
    fontSize: 13, pointerEvents: 'all',
  },
  toggleRow: { display: 'flex', flexDirection: 'column', gap: 5 },
  toggle: {
    display: 'flex', alignItems: 'center', gap: 8,
    cursor: 'pointer', pointerEvents: 'all', userSelect: 'none',
    fontSize: 13,
  },
  dot: (color, on) => ({
    width: 10, height: 10, borderRadius: '50%',
    background: on ? color : '#333',
    boxShadow: on ? `0 0 6px ${color}` : 'none',
    flexShrink: 0,
  }),
  search: {
    width: '100%', background: '#0a0a1e', color: '#ccd',
    border: '1px solid #334', borderRadius: 4, padding: '5px 8px',
    fontSize: 13, outline: 'none', pointerEvents: 'all',
    boxSizing: 'border-box',
  },
  nodeTitle: { fontSize: 14, fontWeight: 'bold', color: '#fff', marginBottom: 6 },
  meta: { fontSize: 12, color: '#889', lineHeight: 1.6 },
  badge: (color) => ({
    display: 'inline-block', background: color + '33', color,
    border: `1px solid ${color}66`, borderRadius: 4,
    padding: '1px 6px', fontSize: 11, marginLeft: 6,
  }),
  connList: { marginTop: 8, maxHeight: 110, overflowY: 'auto' },
  connItem: { fontSize: 11, color: '#7af', padding: '2px 0', borderBottom: '1px solid #1a1a2e' },
  hint: { fontSize: 11, color: '#556', textAlign: 'center', marginTop: 4 },
}

export default function HUD() {
  const projects     = useGraphStore(s2 => s2.projects)
  const projectId    = useGraphStore(s2 => s2.projectId)
  const setProjectId = useGraphStore(s2 => s2.setProjectId)
  const edgeToggles  = useGraphStore(s2 => s2.edgeToggles)
  const toggleEdge   = useGraphStore(s2 => s2.toggleEdgeType)
  const hoveredNode  = useGraphStore(s2 => s2.hoveredNode)
  const selectedNode = useGraphStore(s2 => s2.selectedNode)
  const clearSelect  = useGraphStore(s2 => s2.clearSelection)
  const searchQuery  = useGraphStore(s2 => s2.searchQuery)
  const setSearch    = useGraphStore(s2 => s2.setSearchQuery)
  const edges        = useGraphStore(s2 => s2.edges)
  const nodes        = useGraphStore(s2 => s2.nodes)
  const nodeCount    = useGraphStore(s2 => s2.nodes.length)
  const edgeCount    = useGraphStore(s2 => s2.edges.length)

  const connectedNodes = selectedNode
    ? (() => {
        const ids = new Set()
        for (const e of edges) {
          if (e.from === selectedNode.id) ids.add(e.to)
          if (e.to === selectedNode.id) ids.add(e.from)
        }
        return nodes.filter(n => ids.has(n.id) && n.id !== selectedNode.id)
      })()
    : []

  const activeNode = hoveredNode || selectedNode

  return (
    <div style={s.root}>
      {/* top-left: project + search + toggles */}
      <div style={s.topLeft}>
        <div style={s.panel}>
          <div style={s.label}>Project</div>
          <select
            style={s.select}
            value={projectId || ''}
            onChange={e => setProjectId(e.target.value || null)}
          >
            <option value="">All projects</option>
            {projects.map(p => (
              <option key={p.project_id} value={p.project_id}>{p.project_id}</option>
            ))}
          </select>
        </div>

        <div style={s.panel}>
          <div style={s.label}>Search node</div>
          <input
            style={s.search}
            placeholder="name..."
            value={searchQuery}
            onChange={e => setSearch(e.target.value)}
          />
        </div>

        <div style={s.panel}>
          <div style={s.label}>Edge types</div>
          <div style={s.toggleRow}>
            {EDGE_TYPES.map(t => (
              <div key={t} style={s.toggle} onClick={() => toggleEdge(t)}>
                <div style={s.dot(EDGE_COLOR[t] || '#888', edgeToggles[t])} />
                <span style={{ color: edgeToggles[t] ? '#ccd' : '#445' }}>{t}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* top-right: stats */}
      <div style={{ ...s.topRight }}>
        <div style={{ ...s.panel, fontSize: 12, color: '#667', textAlign: 'right' }}>
          {nodeCount.toLocaleString()} nodes &nbsp;·&nbsp; {edgeCount.toLocaleString()} edges
        </div>
      </div>

      {/* selected node detail */}
      {selectedNode && (
        <div style={s.topRight}>
          <div style={{ ...s.panel, marginTop: 36 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <div style={s.nodeTitle}>
                {selectedNode.label}
                <span style={s.badge(TYPE_COLOR[selectedNode.type] || '#888')}>{selectedNode.type}</span>
              </div>
              <div
                style={{ cursor: 'pointer', color: '#556', pointerEvents: 'all', fontSize: 16 }}
                onClick={clearSelect}
              >✕</div>
            </div>
            <div style={s.meta}>
              <div>Project: <span style={{ color: '#aac' }}>{selectedNode.project_id}</span></div>
              <div>Language: <span style={{ color: '#aac' }}>{selectedNode.language}</span></div>
              {selectedNode.file_path && (
                <div style={{ wordBreak: 'break-all' }}>
                  File: <span style={{ color: '#aac' }}>{selectedNode.file_path.split('/').pop()}</span>
                </div>
              )}
            </div>
            {connectedNodes.length > 0 && (
              <div style={s.connList}>
                <div style={{ ...s.label, marginTop: 8 }}>Connected ({connectedNodes.length})</div>
                {connectedNodes.slice(0, 30).map(n => (
                  <div key={n.id} style={s.connItem}>
                    <span style={{ color: TYPE_COLOR[n.type] || '#888' }}>●</span> {n.label}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}

      {/* hover tooltip (bottom right) */}
      {hoveredNode && hoveredNode.id !== selectedNode?.id && (
        <div style={s.tooltip}>
          <div style={s.panel}>
            <div style={s.nodeTitle}>
              {hoveredNode.label}
              <span style={s.badge(TYPE_COLOR[hoveredNode.type] || '#888')}>{hoveredNode.type}</span>
            </div>
            <div style={s.meta}>
              <div>{hoveredNode.project_id} · {hoveredNode.language}</div>
            </div>
          </div>
        </div>
      )}

      {/* bottom hint */}
      {!selectedNode && !hoveredNode && (
        <div style={s.bottomLeft}>
          <div style={s.hint}>click node to focus · scroll to zoom · drag to rotate</div>
        </div>
      )}
    </div>
  )
}
