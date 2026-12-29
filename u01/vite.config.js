import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';
// SRC=solution serves the model answer instead of your code
export default defineConfig({ plugins: [react()], define: { __SRC__: JSON.stringify(process.env.SRC || 'src') }, server: { port: 5173, strictPort: true, allowedHosts: true, proxy: { '/api': 'http://127.0.0.1:8000' } } });
