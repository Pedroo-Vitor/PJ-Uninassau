import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// No Docker Compose, defina VITE_PROXY_TARGET=http://backend:5000
const alvoApi = process.env.VITE_PROXY_TARGET || 'http://127.0.0.1:5000'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': alvoApi
    }
  }
})