import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const BACKEND_PORT = parseInt(process.env.VITE_BACKEND_PORT || '9000')
const FRONTEND_PORT = parseInt(process.env.VITE_PORT || '5173')

export default defineConfig({
  plugins: [react()],
  server: {
    port: FRONTEND_PORT,
    proxy: {
      '/api': {
        target: `http://localhost:${BACKEND_PORT}`,
        changeOrigin: true,
      }
    }
  }
})
