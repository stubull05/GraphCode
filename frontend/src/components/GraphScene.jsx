import { useRef, useEffect } from 'react'
import { Canvas, useThree, useFrame } from '@react-three/fiber'
import { OrbitControls, Stars } from '@react-three/drei'
import * as THREE from 'three'
import Nodes from './Node'
import Edges from './Edge'
import { useGraphStore } from '../store/graphStore'

const _pos = new THREE.Vector3()

function CameraRig({ controlsRef }) {
  const { camera, gl } = useThree()
  const selectedNode = useGraphStore(s => s.selectedNode)
  const focusMode    = useGraphStore(s => s.focusMode)
  const tweening     = useRef(false)
  const targetPos    = useRef(new THREE.Vector3())
  const targetLook   = useRef(new THREE.Vector3())

  // Trigger focus only when a new node is selected — NOT when positions update.
  // Reading positions via getState() avoids positions being a React dep, which
  // was causing the tween to re-arm on every 7s poll re-render.
  useEffect(() => {
    if (focusMode && selectedNode) {
      const p = useGraphStore.getState().positions[selectedNode.id]
      if (!p) return
      targetLook.current.set(p.x, p.y, p.z)
      _pos.copy(camera.position).normalize().multiplyScalar(120)
      targetPos.current.set(p.x + _pos.x, p.y + _pos.y, p.z + _pos.z)
      tweening.current = true
    }
  }, [focusMode, selectedNode])

  // Cancel the tween the moment the user touches the canvas (orbit/pan/zoom).
  // If the pointer lands on a node, selectNode fires after this, and the
  // subsequent useEffect above re-arms the tween for that new selection.
  useEffect(() => {
    const cancel = () => { tweening.current = false }
    gl.domElement.addEventListener('pointerdown', cancel)
    return () => gl.domElement.removeEventListener('pointerdown', cancel)
  }, [gl])

  useFrame(() => {
    if (!tweening.current) return
    camera.position.lerp(targetPos.current, 0.06)
    // Keep OrbitControls target in sync so the orbit pivot follows the node
    if (controlsRef.current) controlsRef.current.target.lerp(targetLook.current, 0.06)
    if (camera.position.distanceTo(targetPos.current) < 0.5) {
      tweening.current = false
      if (controlsRef.current) controlsRef.current.target.copy(targetLook.current)
    }
  })

  return null
}

export default function GraphScene({ onNodeClick }) {
  const controlsRef = useRef()
  return (
    <Canvas
      camera={{ position: [0, 0, 280], fov: 60, near: 1, far: 5000 }}
      style={{ width: '100%', height: '100%', background: '#050510' }}
      gl={{ antialias: true, toneMapping: THREE.NoToneMapping }}
    >
      <ambientLight intensity={0.4} />
      <pointLight position={[200, 200, 200]} intensity={1.2} />
      <pointLight position={[-200, -200, -200]} intensity={0.6} color={0x4466ff} />

      <Stars radius={1500} depth={80} count={4000} factor={5} fade speed={0.3} />

      <Edges />
      <Nodes onNodeClick={onNodeClick} />
      <CameraRig controlsRef={controlsRef} />

      <OrbitControls
        ref={controlsRef}
        enableDamping
        dampingFactor={0.08}
        rotateSpeed={0.6}
        zoomSpeed={1.2}
        minDistance={20}
        maxDistance={1500}
      />
    </Canvas>
  )
}
