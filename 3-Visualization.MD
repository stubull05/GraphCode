You are a senior frontend + visualization engineer.

Your task is to build a PRODUCTION-READY 3D graph visualization UI that connects to an existing backend code graph system.

---

# 🎯 GOAL

Build a fully functional web app that visualizes a code dependency graph in 3D space.

The graph represents:
- functions (nodes)
- classes (nodes)
- file relationships
- call relationships (edges)

It must connect to a FastAPI backend that exposes:

GET /graph?project_id=xyz
GET /graph/full

---

# ⚠️ NON-NEGOTIABLE REQUIREMENTS

- Must be fully runnable
- Must not use mock data unless backend is unavailable
- Must fetch real graph data from API
- Must be interactive (zoom, pan, click)
- Must use real 3D rendering (NOT 2D fallback)
- Must be production-grade React code

---

# 🧱 TECH STACK (MANDATORY)

Frontend:
- React (Vite preferred)
- Three.js via React Three Fiber
- Drei helpers (@react-three/drei)
- D3-force-3d (for layout simulation)

Optional:
- Zustand (state management)

---

# 🌐 BACKEND ASSUMPTION

Backend provides:

GET http://localhost:8000/graph/full

Response format:

{
  "nodes": [
    { "id": "a", "type": "function", "label": "login" }
  ],
  "edges": [
    { "from": "a", "to": "b", "type": "CALLS" }
  ]
}

---

# 🧠 CORE FEATURES

## 1. 3D FORCE GRAPH

- Nodes rendered as spheres
- Edges rendered as lines
- Force-directed layout in 3D space
- Nodes repel each other naturally

---

## 2. INTERACTION

- Click node → highlight connected nodes
- Hover → show tooltip with metadata
- Scroll → zoom in/out
- Drag → rotate scene

---

## 3. VISUAL LAYERS

Add toggles for:

- CALLS edges
- IMPORTS edges
- FILE-level grouping

---

## 4. CLUSTERING

Automatically group nodes by:
- file
- module
- project

Render clusters visually (color or spatial grouping)

---

## 5. REAL-TIME DATA (IMPORTANT)

- Fetch graph on load
- Poll every 5–10 seconds OR support WebSocket hook (optional)
- Update graph without full reload

---

## 6. PERFORMANCE REQUIREMENTS

- Must handle at least 5,000 nodes
- Use instanced rendering if needed
- Avoid full re-render on updates

---

# 🧱 PROJECT STRUCTURE

frontend/
├── src/
│   ├── components/
│   │   ├── GraphScene.jsx
│   │   ├── Node.jsx
│   │   ├── Edge.jsx
│   │   └── HUD.jsx
│   │
│   ├── hooks/
│   │   └── useGraphData.js
│   │
│   ├── store/
│   │   └── graphStore.js
│   │
│   ├── utils/
│   │   └── layout3d.js
│   │
│   └── App.jsx
│
├── package.json
└── vite.config.js

---

# 🔥 GRAPH BEHAVIOR (IMPORTANT)

Nodes must:

- float in 3D space using force simulation
- stabilize after initial load
- maintain positions unless updated

Edges must:

- update dynamically
- connect correct node IDs
- not duplicate

---

# 🎨 VISUAL DESIGN REQUIREMENTS

- Dark background (code/space aesthetic)
- Glowing nodes
- Soft neon edges
- Color by type:
  - function = blue
  - class = purple
  - file = green

---

# 🧠 ADVANCED FEATURE (IF POSSIBLE)

Add:

"Focus Mode"

When user clicks a node:
- center camera on it
- fade unrelated nodes
- highlight execution path outward

---

# 🚫 DO NOT

- Do NOT use static mock-only graphs
- Do NOT build a 2D graph
- Do NOT skip interaction features
- Do NOT simplify to a dashboard

---

# 🏁 SUCCESS CRITERIA

The app is complete ONLY if:

- It renders a 3D graph from backend data
- Nodes are interactive
- Graph updates dynamically
- Layout is force-directed
- UI feels like an exploration tool, not a chart

---

# 📦 OUTPUT FORMAT

Return:

1. Full folder structure
2. ALL source files
3. package.json with dependencies
4. Vite config
5. Run instructions

NO explanations.

Begin.