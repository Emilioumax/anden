// Permite usar Andén sin internet, y también con señal que no responde (túneles, wifi saturado).
const CACHE = 'anden-1.1.1';
const ESPERA = 2500; // milisegundos que se le dan a la red antes de usar lo guardado

const pedir = async u => {
  const r = await fetch(u, { cache: 'no-store' });
  if (!r.ok) throw new Error(`${r.status} ${u}`); // instalación a medias no: se conserva la versión anterior
  return r;
};
self.addEventListener('install', e => e.waitUntil((async () => {
  const c = await caches.open(CACHE), r = await pedir('./'), html = await r.clone().text();
  // Guarda lo que la página carga, sin depender de los nombres que genere la compilación
  const urls = [...html.matchAll(/(?:src|href)="([^"#]+)"/g)].map(m => new URL(m[1], self.registration.scope)).filter(u => u.origin === location.origin);
  await Promise.all([...urls, ...['cierres.json', 'dia.webp', 'noche.webp'].map(n => new URL(n, self.registration.scope))].map(async u => c.put(u, await pedir(u))));
  await c.put('./', r);
  await self.skipWaiting();
})()));

self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith('anden-') && k !== CACHE) await caches.delete(k);
  await self.clients.claim();
})()));

self.addEventListener('fetch', e => {
  const u = new URL(e.request.url), raiz = new URL(self.registration.scope).pathname;
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  const portada = e.request.mode === 'navigate' && (u.pathname === raiz || u.pathname === `${raiz}index.html`);
  if (e.request.mode === 'navigate' && !portada) return; // otras páginas, como la de privacidad: directo a la red
  const clave = portada ? './' : e.request, esCierres = u.pathname.endsWith('/cierres.json'), corte = new AbortController();
  const red = fetch(portada ? self.registration.scope : e.request, { signal: corte.signal }).then(async r => {
    if (r.ok && !r.redirected) { const copia = r.clone(); await (await caches.open(CACHE)).put(clave, copia); }
    return r;
  });
  e.waitUntil(red.catch(() => {})); // aunque ya se haya respondido, termina de actualizar lo guardado
  e.respondWith((async () => {
    const g = await caches.match(clave, { ignoreSearch: true });
    if (!g) return red;
    setTimeout(() => corte.abort(), 15000); // una petición colgada no debe estorbar a las siguientes
    // La página y los cierres: lo más nuevo, si llega a tiempo y bien. Lo demás: lo guardado.
    if (!portada && !esCierres) return g;
    const tarde = new Promise(si => { setTimeout(si, ESPERA); });
    const r = await Promise.race([red.catch(() => null), tarde]);
    if (r && r.ok) return r;
    if (!r && esCierres) e.waitUntil(avisarSiCambio(g.clone(), red));
    return g;
  })());
});

// Si los cierres llegaron tarde y son otros, la app abierta los vuelve a leer.
async function avisarSiCambio(antes, red) {
  try {
    await red;
    const ahora = await caches.match(new URL('cierres.json', self.registration.scope));
    if (await ahora.text() !== await antes.text()) for (const c of await self.clients.matchAll()) c.postMessage('cierres');
  } catch { /* siguió sin responder: se queda lo guardado */ }
}
