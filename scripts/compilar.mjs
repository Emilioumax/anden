// Compila la web tal como se publica. Con los mismos archivos da siempre el mismo resultado, y por eso GitHub puede comprobar
// que listo-para-publicar/ salió de src/ y nadie la cambió por fuera.   Uso: node scripts/compilar.mjs listo-para-publicar
import { createRequire } from 'node:module';
import { cpSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { csp } from '../csp.js';

const raiz = resolve(dirname(fileURLToPath(import.meta.url)), '..'), salida = resolve(process.argv[2] ?? join(raiz, 'listo-para-publicar'));
if (salida === raiz || raiz.startsWith(salida)) throw new Error('La carpeta de salida se vacía: no puede ser la del proyecto.');
rmSync(salida, { recursive: true, force: true }); mkdirSync(salida, { recursive: true }); cpSync(join(raiz, 'public'), salida, { recursive: true });

await createRequire(import.meta.url)('esbuild').build({
  absWorkingDir: raiz, entryPoints: ['src/main.jsx'], outfile: join(salida, 'app.js'), nodePaths: (process.env.NODE_PATH ?? '').split(':').filter(Boolean),
  bundle: true, minify: true, jsx: 'automatic', target: ['es2019', 'safari14', 'chrome80'], supported: { destructuring: true },
  loader: { '.woff': 'dataurl' }, define: { 'process.env.NODE_ENV': '"production"' }, logLevel: 'warning',
});

const cambia = (s, a, b) => { if (s.split(a).length !== 2) throw new Error(`index.html cambió: no está ${a}`); return s.replace(a, () => b); };
let s = readFileSync(join(raiz, 'index.html'), 'utf8');
s = cambia(s, '<script type="module" src="/src/main.jsx"></script>', '<script src="./app.js"></script>');
s = cambia(s, '<meta charset="utf-8">', `<meta charset="utf-8">\n  <meta http-equiv="Content-Security-Policy" content="${csp}">\n  <meta name="referrer" content="no-referrer">`);
s = cambia(s, '</head>', '  <link rel="stylesheet" href="./app.css">\n</head>');
writeFileSync(join(salida, 'index.html'), s);
