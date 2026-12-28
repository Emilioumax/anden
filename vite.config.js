import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { csp } from './csp.js';

// Solo al compilar: mientras se programa, Vite necesita código en línea.
const seguridad = {
  name: 'seguridad', apply: 'build',
  transformIndexHtml: () => [
    { tag: 'meta', attrs: { 'http-equiv': 'Content-Security-Policy', content: csp }, injectTo: 'head-prepend' },
    { tag: 'meta', attrs: { name: 'referrer', content: 'no-referrer' }, injectTo: 'head-prepend' },
  ],
};
export default defineConfig({ base: './', plugins: [react(), seguridad] });
