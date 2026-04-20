import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// https://vitejs.dev/config/
// I udvikling (npm run dev) bruges relative base for lokal preview.
// I production-build (npm run build) bruges GitHub Pages-subpathen.
export default defineConfig(({ command }) => ({
  plugins: [react()],
  base: command === 'build' ? '/beloebsreform-dashboard/' : './',
  build: {
    outDir: 'dist',
    assetsDir: 'assets',
    sourcemap: false,
  },
}));
