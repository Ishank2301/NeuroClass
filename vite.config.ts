import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';

// https://vitejs.dev/config/
export default defineConfig(({ mode }) => ({
  plugins: [
    react(),
    tailwindcss(),
    mode === 'demo' && {
      name: 'synthetic-demo',
      transformIndexHtml: {
        order: 'pre',
        handler: (html: string) => html
          .replace('/src/main.tsx', '/src/demo.tsx')
          .replaceAll('NeuroClass - Precision AI', 'NeuroClass | Synthetic MRI Lab')
          .replace(/Precision AI medical platform[^"]+/g, 'Explore image transformations on synthetic MRI examples. Educational demonstration only.'),
      },
    },
  ],
  server: {
    host: '0.0.0.0',
    port: 3000,
    allowedHosts: true,
    hmr: false,
  }
}));
