import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// In dev mode (`npm run dev`, port 5173) every API call is forwarded to FastAPI on port 8000.
const API = 'http://localhost:8000'
const apiPaths = ['/scenarios', '/match', '/compare', '/graph', '/closures', '/edge', '/health']

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: Object.fromEntries(apiPaths.map((p) => [p, { target: API, changeOrigin: true }])),
  },
  build: { outDir: 'dist', emptyOutDir: true, chunkSizeWarningLimit: 2000 },
})
