import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// Dev-Server proxy: /api geht an das FastAPI-Backend auf Port 8000
export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://127.0.0.1:8000',
    },
  },
})
