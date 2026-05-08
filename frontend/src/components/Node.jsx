import { useRef, useMemo, useEffect } from 'react'
import { useThree } from '@react-three/fiber'
import * as THREE from 'three'
import { useGraphStore } from '../store/graphStore'

const TYPE_COLOR = {
  function:  0x4488ff,
  class:     0xaa44ff,
  struct:    0xcc66ff,
  interface: 0x8844cc,
  enum:      0x44ffaa,
  file:      0x44ff88,
  table:     0x22cc66,
  view:      0x33ddaa,
}
const DEFAULT_COLOR  = 0x888888
const SELECTED_COLOR = 0xffdd00
const HOVER_COLOR    = 0xffffff
const DIM_OPACITY    = 0.12

const _dummy   = new THREE.Object3D()
const _color   = new THREE.Color()

function nodeColor(type) {
  return TYPE_COLOR[type] ?? DEFAULT_COLOR
}

export default function Nodes({ onNodeClick }) {
  const nodes        = useGraphStore(s => s.nodes)
  const positions    = useGraphStore(s => s.positions)
  const selectedNode = useGraphStore(s => s.selectedNode)
  const hoveredNode  = useGraphStore(s => s.hoveredNode)
  const focusMode    = useGraphStore(s => s.focusMode)
  const searchQuery  = useGraphStore(s => s.searchQuery)
  const connectedIds = useGraphStore(s => s.connectedIds)
  const hoverNode    = useGraphStore(s => s.hoverNode)
  const meshRef      = useRef()
  const { gl }       = useThree()

  const visibleNodes = useMemo(() =>
    nodes.filter(n => positions[n.id]),
    [nodes, positions]
  )

  const connSet = useMemo(() =>
    selectedNode ? connectedIds(selectedNode.id) : null,
    [selectedNode, connectedIds]
  )

  const searchSet = useMemo(() => {
    if (!searchQuery) return null
    const q = searchQuery.toLowerCase()
    return new Set(nodes.filter(n => n.label?.toLowerCase().includes(q)).map(n => n.id))
  }, [searchQuery, nodes])

  // update instance matrices + colors
  useEffect(() => {
    const mesh = meshRef.current
    if (!mesh || !visibleNodes.length) return

    for (let i = 0; i < visibleNodes.length; i++) {
      const n   = visibleNodes[i]
      const pos = positions[n.id]
      _dummy.position.set(pos.x, pos.y, pos.z)
      _dummy.updateMatrix()
      mesh.setMatrixAt(i, _dummy.matrix)

      let col = nodeColor(n.type)
      let dimmed = false

      if (focusMode && connSet && !connSet.has(n.id)) dimmed = true
      if (searchSet && !searchSet.has(n.id)) dimmed = true

      if (n.id === hoveredNode?.id) {
        _color.setHex(HOVER_COLOR)
      } else if (n.id === selectedNode?.id) {
        _color.setHex(SELECTED_COLOR)
      } else if (dimmed) {
        _color.setHex(col).multiplyScalar(DIM_OPACITY)
      } else {
        _color.setHex(col)
      }

      mesh.setColorAt(i, _color)
    }

    mesh.instanceMatrix.needsUpdate = true
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true
  }, [visibleNodes, positions, selectedNode, hoveredNode, focusMode, connSet, searchSet])

  const handlePointerMove = (e) => {
    e.stopPropagation()
    const n = visibleNodes[e.instanceId]
    if (n) hoverNode(n)
    gl.domElement.style.cursor = 'pointer'
  }

  const handlePointerOut = () => {
    hoverNode(null)
    gl.domElement.style.cursor = 'default'
  }

  const handleClick = (e) => {
    e.stopPropagation()
    const n = visibleNodes[e.instanceId]
    if (n) onNodeClick?.(n)
  }

  if (!visibleNodes.length) return null

  return (
    <instancedMesh
      ref={meshRef}
      args={[null, null, visibleNodes.length]}
      onClick={handleClick}
      onPointerMove={handlePointerMove}
      onPointerOut={handlePointerOut}
      frustumCulled={false}
    >
      <sphereGeometry args={[4, 12, 12]} />
      <meshStandardMaterial
        vertexColors
        emissiveIntensity={0.6}
        roughness={0.3}
        metalness={0.2}
        toneMapped={false}
      />
    </instancedMesh>
  )
}
