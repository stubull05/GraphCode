// Runs the force simulation in a Web Worker to keep the main thread free.
// onProgress(positions) is called after the initial scatter and every 20 ticks.
export function runLayout(nodes, edges, onProgress) {
  return new Promise((resolve, reject) => {
    if (!nodes.length) { resolve({}); return }

    const worker = new Worker(
      new URL('../workers/layout.worker.js', import.meta.url),
      { type: 'module' }
    )

    worker.onmessage = ({ data }) => {
      if (data.type === 'progress') {
        onProgress?.(data.positions)
      } else if (data.type === 'done') {
        resolve(data.positions)
        worker.terminate()
      }
    }

    worker.onerror = (e) => { reject(e); worker.terminate() }

    worker.postMessage({ nodes, edges })
  })
}
