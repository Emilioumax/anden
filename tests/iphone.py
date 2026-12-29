"""Prueba la app web tal como va dentro del IPA, con el puente de iPhone simulado. El motor es Chromium, no Safari.
Uso: python tests/iphone.py Anden.ipa"""
import datetime, http.server, json, sys, threading, zipfile
from playwright.sync_api import sync_playwright
z = zipfile.ZipFile(sys.argv[1]); W = 'Payload/Anden.app/www'; T = {'html': 'text/html', 'js': 'text/javascript', 'css': 'text/css', 'json': 'application/json', 'webp': 'image/webp'}
class S(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        try: d = z.read(W + s.path.split('?')[0])
        except KeyError: s.send_error(404); return
        if s.path.startswith('/app.js'):  # aquí la dirección empieza con http: y no con anden:
            assert d.count(b'"anden:"') == 1; d = d.replace(b'"anden:"', b'"http:"')
        if s.path.startswith('/index.html'): d = d.replace(b'anden:;', b';').replace(b'anden: ', b' ')
        s.send_response(200); s.send_header('Content-Type', T[s.path.split('?')[0].split('.')[-1]] + '; charset=utf-8'); s.end_headers(); s.wfile.write(d)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), S); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}/index.html'
fallas = []
def ok(q, si, x=''): print('  bien ' if si else '  FALLA', q, '' if si else x); si or fallas.append(q)
with sync_playwright() as p:
    b = p.chromium.launch()
    def nueva(respuestas, **k):
        c = b.new_context(locale='es-MX', **({**p.devices['iPhone 13'], **k})); g = c.new_page(); g.ordenes = []; g.err = []; g.fuera = []; cola = list(respuestas)
        g.on('pageerror', lambda e: g.err.append(str(e))); g.on('console', lambda m: m.type == 'error' and g.err.append(m.text)); g.on('request', lambda r: g.fuera.append(r.url) if not r.url.startswith((U[:-10], 'data:')) else None)
        def prompt(d):
            g.ordenes.append(d.default_value); d.accept('')
            if d.default_value.startswith('ubicar:') and cola:
                r = cola.pop(0)
                if r: g.evaluate(f'setTimeout(()=>window.andenUbicacion&&andenUbicacion({r}),50)')
        g.on('dialog', prompt); g.clock.install(time=datetime.datetime(2026, 12, 28, 18, tzinfo=datetime.timezone.utc)); g.clock.resume(); g.goto(U); g.wait_for_selector('.cabeza'); return g
    g = nueva([])
    ok('abre y avisa tema, sección y avisos', set(g.ordenes) >= {'tema:claro', 'seccion:inicio'} and any(o.startswith('avisos:') for o in g.ordenes), g.ordenes); ok('sin errores', not g.err, g.err)
    ok('no repite la barra de secciones', not g.is_visible('.barra'))
    g.evaluate("andenIr('mapa')"); g.wait_for_timeout(200); ok('la barra nativa cambia de sección', g.is_visible('.mapa') and g.ordenes[-1] == 'seccion:mapa', g.ordenes)
    g.evaluate("andenIr('nada')"); g.wait_for_timeout(100); ok('ignora secciones desconocidas', g.ordenes[-1] == 'seccion:mapa'); g.evaluate("andenIr('inicio')"); g.wait_for_timeout(200)
    g.click('.parada.origen'); ok('al buscar oculta la barra', g.ordenes[-1] == 'barra:no', g.ordenes); g.evaluate("andenIr('avisos')"); g.wait_for_timeout(200); ok('al cambiar de sección cierra el buscador', 'barra:si' in g.ordenes and not g.locator('dialog[open]').count(), g.ordenes); g.evaluate("andenIr('inicio')"); g.wait_for_timeout(200)
    for k, t in (('origen', 'pantitlan'), ('destino', 'universidad')): g.click(f'.parada.{k}'); g.fill('#buscar-estacion', t); g.keyboard.press('Enter'); g.wait_for_selector('.selector', state='detached')
    g.click('.boton.amarillo'); ok('calcula rutas', '41 min' in g.inner_text('.opciones')); g.click('[aria-label="Compartir"]'); g.wait_for_timeout(150); ok('comparte por la app', g.ordenes[-1].startswith('compartir:Pantitlán a Universidad en Metro'), g.ordenes)
    g.goto(U + '#avisos'); g.wait_for_timeout(300); ok('avisos incluidos', 'revisada el' in g.inner_text('main')); g.goto(U + '#perfil'); g.wait_for_timeout(200); t = g.inner_text('main'); ok('no ofrece instalarse', 'Instalar' not in t); g.click('text=Aviso de privacidad'); ok('el aviso de privacidad va dentro', 'Qué guarda y dónde' in g.inner_text('dialog')); g.click('dialog >> [aria-label=Cerrar]'); g.wait_for_timeout(150)
    g.get_by_label('Oscura').check(); g.wait_for_timeout(150); ok('cambia la barra de estado', g.ordenes[-1] == 'tema:oscuro'); ok('nada sale de la app', not g.fuera, g.fuera); ok('sin errores', not g.err, g.err)
    g = nueva([], color_scheme='dark'); ok('sigue el modo oscuro del iPhone', 'tema:oscuro' in g.ordenes and 'tema:claro' not in g.ordenes, g.ordenes)
    for n, r, espera, pide in (('ubicación precisa', ['0,19.4352,-99.1413,65'], 'en línea recta', ['ubicar:red']), ('ubicación aproximada', ['0,19.4352,-99.1413,3000'], 'ubicación aproximada', ['ubicar:red']), ('sin red recurre al GPS', ['2', '0,19.4352,-99.1413'], 'Bellas Artes', ['ubicar:red', 'ubicar:gps']), ('sin permiso lo explica', ['1'], 'No diste permiso', ['ubicar:red']), ('sin señal lo explica', ['2', '2'], 'No se pudo obtener', ['ubicar:red', 'ubicar:gps'])):
        g = nueva(r); g.click('.parada.origen'); g.click('text=Estaciones cerca de mí'); g.wait_for_timeout(500); t = g.inner_text('.selector-lista')[:140]; ok(n, espera in t and [o for o in g.ordenes if o.startswith('ubicar')] == pide and not g.err, (t, g.ordenes, g.err))
    b.close()
print('\nFALLAS:', fallas or 'ninguna'); sys.exit(bool(fallas))
