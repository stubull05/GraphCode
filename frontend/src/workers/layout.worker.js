import {
  forceSimulation,
  forceLink,
  forceManyBody,
  forceCenter,
  forceCollide,
} from 'd3-force-3d'

const SPREAD = 100  // reduced from 250 — tighter initial scatter compresses final layout
const BATCH  = 20   // emit intermediate positions every N ticks
const TICKS  = 80   // total ticks — good enough for visual convergence

self.onmessage = ({ data: { nodes, edges } }) => {
  if (!nodes.length) { self.postMessage({ type: 'done', positions: {} }); return }

  const nodeMap = {}
  const simNodes = nodes.map(n => {
    const sn = {
      id: n.id,
      x: (Math.random() - 0.5) * SPREAD,
      y: (Math.random() - 0.5) * SPREAD,
      z: (Math.random() - 0.5) * SPREAD,
    }
    nodeMap[n.id] = sn
    return sn
  })

  const simLinks = edges
    .filter(e => nodeMap[e.from] && nodeMap[e.to])
    .map(e => ({ source: e.from, target: e.to }))

  const sim = forceSimulation(simNodes, 3)
    // Shorter links pull connected nodes closer together
    .force('link', forceLink(simLinks).id(d => d.id).distance(12).strength(0.9))
    // Weaker, shorter-range repulsion keeps nodes from blowing the graph apart
    .force('charge', forceManyBody().strength(-15).distanceMax(80))
    // Stronger centering collapses the cluster toward origin
    .force('center', forceCenter(0, 0, 0).strength(1.0))
    .force('collide', forceCollide(5))
    .stop()

  function snapshot() {
    const p = {}
    for (const sn of simNodes) p[sn.id] = { x: sn.x, y: sn.y, z: sn.z }
    return p
  }

  // Emit initial random positions immediately so nodes appear right away
  self.postMessage({ type: 'progress', positions: snapshot() })

  for (let i = 0; i < TICKS; i++) {
    sim.tick()
    if ((i + 1) % BATCH === 0) {
      self.postMessage({ type: 'progress', positions: snapshot() })
    }
  }

  self.postMessage({ type: 'done', positions: snapshot() })
}
