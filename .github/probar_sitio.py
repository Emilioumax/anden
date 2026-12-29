"""Abre el sitio ya publicado en Chrome, corta la red y comprueba que siga dando rutas. Uso: python probar_sitio.py https://…/anden/"""
import hashlib, sys, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
U = sys.argv[1].rstrip('/') + '/'; fallas = []
def ok(que, si, extra=''): print('  bien ' if si else '  FALLA', que, '' if si else extra, flush=True); si or fallas.append(que)
baja = lambda f: urllib.request.urlopen(f'{U}{f}?v={time.time()}', timeout=30).read()
archivos = sorted(p for p in Path('listo-para-publicar').iterdir() if p.is_file())
for vez in range(12):   # GitHub tarda un poco en repartir la versión nueva
    distintos = [p.name for p in archivos if hashlib.sha256(baja(p.name)).digest() != hashlib.sha256(p.read_bytes()).digest()]
    if not distintos: break
    time.sleep(10)
ok(f'los {len(archivos)} archivos publicados son los del repositorio', not distintos, distintos)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); c = b.new_context(viewport={'width': 390, 'height': 844}, locale='es-MX', timezone_id='America/Mexico_City'); err = []
    def nueva(): g = c.new_page(); g.on('pageerror', lambda e: err.append(str(e))); return g
    g = nueva(); g.goto(U); g.wait_for_selector('text=¿A dónde vas?'); ok('abre en Inicio', True)
    g.evaluate("localStorage.setItem('anden-viaje', JSON.stringify({origen: 'pantitlan', destino: 'universidad'}))")
    lista = g.evaluate("Promise.race([navigator.serviceWorker.ready.then(() => true), new Promise(r => setTimeout(() => r(false), 30000))])"); ok('se guarda para usarse sin internet', lista)
    for f, t in (('privacidad.html', 'Aviso de privacidad'), ('soporte.html', 'Andén')): g.goto(U + f); ok(f'{f} abre', t in g.inner_text('body'))
    c.set_offline(True); g.close(); g = nueva()
    try:
        g.goto(U + '#rutas'); g.wait_for_selector('.portada'); g.wait_for_timeout(800); ok('sin red: la ruta de 41 minutos', '41 min' in ' '.join(g.inner_text('.portada').split()))
        ok('sin red: la imagen del andén', g.evaluate("(() => { const i = document.querySelector('.escena img'); return i.complete && i.naturalWidth > 0; })()"))
    except Exception as e: ok('sin red: abre', False, str(e)[:300])
    ok('sin errores', not err, err); b.close()
print('FALLAS:', fallas or 'ninguna'); sys.exit(bool(fallas))
