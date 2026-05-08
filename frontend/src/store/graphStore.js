import { create } from 'zustand'

export const useGraphStore = create((set, get) => ({
  nodes: [],
  edges: [],
  positions: {},       // id -> {x, y, z}
  selectedNode: null,
  hoveredNode: null,
  focusMode: false,
  searchQuery: '',
  projectId: null,     // null = all projects
  projects: [],

  edgeToggles: {
    calls: true,
    imports: true,
    includes: true,
    uses: true,
  },

  setGraph(nodes, edges) {
    set({ nodes, edges })
  },

  setPositions(positions) {
    set({ positions })
  },

  selectNode(node) {
    const already = get().selectedNode?.id === node?.id
    set({ selectedNode: already ? null : node, focusMode: !already && node != null })
  },

  hoverNode(node) {
    set({ hoveredNode: node })
  },

  clearSelection() {
    set({ selectedNode: null, focusMode: false })
  },

  toggleEdgeType(type) {
    set(state => ({
      edgeToggles: { ...state.edgeToggles, [type]: !state.edgeToggles[type] }
    }))
  },

  setProjectId(id) {
    set({ projectId: id || null, selectedNode: null, focusMode: false })
  },

  setProjects(projects) {
    set({ projects })
  },

  setSearchQuery(q) {
    set({ searchQuery: q })
  },

  connectedIds(nodeId) {
    const { edges } = get()
    const ids = new Set()
    for (const e of edges) {
      if (e.from === nodeId) ids.add(e.to)
      if (e.to === nodeId) ids.add(e.from)
    }
    ids.add(nodeId)
    return ids
  },
}))
