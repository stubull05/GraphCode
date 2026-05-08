import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const API_TARGET = process.env.VITE_API_URL || 'http://localhost:8000'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/graph':    API_TARGET,
      '/projects': API_TARGET,
      '/search':   API_TARGET,
    },
  },
  preview: {
    port: 5173,
    proxy: {
      '/graph':    API_TARGET,
      '/projects': API_TARGET,
      '/search':   API_TARGET,
    },
  },
})
