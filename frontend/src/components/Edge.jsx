import { useMemo, useRef, useEffect } from 'react'
import * as THREE from 'three'
import { useGraphStore } from '../store/graphStore'

const EDGE_COLORS = {
  calls:    new THREE.Color(0x00e5ff),
  imports:  new THREE.Color(0xff9500),
  includes: new THREE.Color(0xffee00),
  uses:     new THREE.Color(0x88ff44),
}
const DEFAULT_EDGE_COLOR = new THREE.Color(0x446688)
const DIM_ALPHA = 0.06

function edgeColor(type) {
  const key = type?.toLowerCase()
  for (const [k, col] of Object.entries(EDGE_COLORS)) {
    if (key?.includes(k)) return col
  }
  return DEFAULT_EDGE_COLOR
}

export default function Edges() {
  const edges        = useGraphStore(s => s.edges)
  const positions    = useGraphStore(s => s.positions)
  const edgeToggles  = useGraphStore(s => s.edgeToggles)
  const selectedNode = useGraphStore(s => s.selectedNode)
  const focusMode    = useGraphStore(s => s.focusMode)
  const connectedIds = useGraphStore(s => s.connectedIds)

  const connSet = useMemo(() =>
    selectedNode ? connectedIds(selectedNode.id) : null,
    [selectedNode, connectedIds]
  )

  const lineRef = useRef()

  const { geometry, colors } = useMemo(() => {
    const verts  = []
    const cols   = []

    for (const e of edges) {
      const a = positions[e.from]
      const b = positions[e.to]
      if (!a || !b) continue

      // check toggle
      const typeKey = e.type?.toLowerCase()
      let toggled = true
      for (const [k, on] of Object.entries(edgeToggles)) {
        if (typeKey?.includes(k)) { toggled = on; break }
      }
      if (!toggled) continue

      const col = edgeColor(e.type)
      const dim = focusMode && connSet && !(connSet.has(e.from) && connSet.has(e.to))

      const r = dim ? col.r * DIM_ALPHA : col.r
      const g = dim ? col.g * DIM_ALPHA : col.g
      const b2 = dim ? col.b * DIM_ALPHA : col.b

      verts.push(a.x, a.y, a.z, b.x, b.y, b.z)
      cols.push(r, g, b2, r, g, b2)
    }

    const geo = new THREE.BufferGeometry()
    geo.setAttribute('position', new THREE.Float32BufferAttribute(verts, 3))
    geo.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3))
    return { geometry: geo, colors: cols }
  }, [edges, positions, edgeToggles, focusMode, connSet])

  return (
    <lineSegments geometry={geometry} frustumCulled={false}>
      <lineBasicMaterial vertexColors transparent opacity={0.55} />
    </lineSegments>
  )
}
