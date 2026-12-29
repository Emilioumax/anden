"""Prueba la versión web compilada con internet, sin internet, con red atorada y con el servidor fallando.
Uso: python tests/conexion.py [carpeta compilada]"""
import http.server, sys, threading, time, json
from pathlib import Path
from playwright.sync_api import sync_playwright
RAIZ = sys.argv[1] if len(sys.argv) > 1 else 'listo-para-publicar'
modo = {'v': 'bien'}; extra = {}
class S(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=RAIZ, **k)
    def log_message(s, *a): pass
    def end_headers(s): s.send_header('Cache-Control', 'max-age=0, must-revalidate'); super().end_headers()  # como un alojamiento real
    def do_GET(s):
        m = modo['v']
        if m == 'atorada': time.sleep(25)
        if m == 'falla': s.send_error(503); return
        if m == 'lenta': time.sleep(4)
        p = s.path.split('?')[0].lstrip('/')
        if p in extra:
            d = extra[p].encode(); s.send_response(200); s.send_header('Content-Type', 'application/json'); s.send_header('Content-Length', str(len(d))); s.end_headers(); s.wfile.write(d); return
        try: super().do_GET()
        except (BrokenPipeError, ConnectionResetError): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), S); srv.daemon_threads = True; srv.handle_error = lambda *a: None  # la app corta las peticiones colgadas
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_port}/'
malas = []
def ver(que, ok, nota=''):
    print('  bien ' if ok else '  MAL  ', que, nota); ok or malas.append(que)
VIAJE = json.dumps({'origen': None, 'destino': None})
def abrir(pg, espera=12000):
    pg.goto('about:blank'); t = time.time()  # arranque real, no un cambio de sección
    try: pg.goto(URL, wait_until='commit', timeout=espera); pg.wait_for_selector('.barra', timeout=espera); return time.time() - t
    except Exception as e: return None
def ruta(pg):
    pg.goto(URL + '#rutas'); pg.wait_for_selector('.portada')
    for i, n in enumerate(('Pantitlán', 'Universidad')):
        pg.goto(URL + '#inicio'); pg.wait_for_selector('.parada'); pg.locator('.parada').nth(i).click(); pg.fill('#buscar-estacion', n); pg.keyboard.press('Enter'); pg.wait_for_timeout(250)
    pg.goto(URL + '#rutas'); pg.wait_for_timeout(250); return '41 min' in pg.inner_text('.opciones') and pg.evaluate("document.querySelector('.escena img').decode().then(()=>true,()=>false)")
with sync_playwright() as p:
    b = p.chromium.launch()
    cx = b.new_context(viewport={'width': 390, 'height': 844}); pg = cx.new_page(); err = []
    pg.on('pageerror', lambda e: err.append(str(e)))
    print('Con internet'); t = abrir(pg); ver('abre', t is not None, f'{t:.2f} s'); ver('calcula una ruta', ruta(pg))
    pg.evaluate('navigator.serviceWorker.ready.then(()=>1)'); pg.wait_for_timeout(1500)
    print('Sin internet'); cx.set_offline(True); srv_modo = modo
    t = abrir(pg); ver('abre en frío', t is not None, f'{t:.2f} s' if t else ''); ver('calcula una ruta', ruta(pg))
    pg.goto(URL + '#avisos'); pg.wait_for_timeout(600); a = pg.inner_text('body'); ver('muestra los avisos guardados', 'No se pudo cargar' not in a and 'revisada el' in a)
    pg.goto(URL + '#mapa'); pg.wait_for_timeout(500); ver('muestra el mapa', pg.locator('svg').count() > 0)
    cx.set_offline(False)
    print('Red atorada: hay señal pero nada responde'); modo['v'] = 'atorada'
    t = abrir(pg); ver('abre en menos de 4 s', t is not None and t < 4, f'{t:.2f} s' if t else 'no abrió en 12 s')
    if t: 
        pg.goto(URL + '#avisos'); pg.wait_for_timeout(4500); a = pg.inner_text('body'); ver('avisos guardados', 'revisada el' in a, '' )
    pg.close(); modo['v'] = 'bien'; time.sleep(.5); pg = cx.new_page(); pg.on('pageerror', lambda e: err.append(str(e)))
    print('El servidor falla (503)'); modo['v'] = 'falla'
    t = abrir(pg, 6000); ver('abre', t is not None, f'{t:.2f} s' if t else '')
    if t: pg.goto(URL + '#avisos'); pg.wait_for_timeout(3500); ver('usa los avisos guardados', 'revisada el' in pg.inner_text('body'))
    print('Vuelve internet con un cierre nuevo'); modo['v'] = 'bien'
    extra['cierres.json'] = json.dumps({'actualizado': '2026-12-26', 'estaciones': ['Zócalo/Tenochtitlan'], 'tramos': [], 'avisos': []})
    abrir(pg); pg.goto(URL + '#avisos'); pg.wait_for_timeout(800); ver('llega sin reinstalar', '1 estación cerrada' in pg.inner_text('body'))
    print('App abierta mientras cambia la lista')
    extra['cierres.json'] = json.dumps({'actualizado': '2026-12-26', 'estaciones': ['Zócalo/Tenochtitlan', 'Allende'], 'tramos': [], 'avisos': []})
    cx.set_offline(True); pg.wait_for_timeout(200); cx.set_offline(False); pg.wait_for_timeout(4500); ver('se entera al recuperar la señal', '2 estaciones cerradas' in pg.inner_text('body'))
    print('La lista nueva llega tarde, a los 4 segundos')
    modo['v'] = 'lenta'; extra['cierres.json'] = json.dumps({'actualizado': '2026-12-26', 'estaciones': ['Zócalo/Tenochtitlan', 'Allende', 'Merced'], 'tramos': [], 'avisos': []})
    abrir(pg); pg.goto(URL + '#avisos'); pg.wait_for_timeout(700); t0 = pg.inner_text('body'); pg.wait_for_timeout(11000); t1 = pg.inner_text('body'); ver('primero la guardada y luego la nueva', '1 estación cerrada' not in t0 and '1 estación cerrada' in t1 and '2 estaciones cerradas' in t1)
    ver('sin errores de código', not err, str(err[:2]))
    b.close()
print('\nFALLAS:', malas or 'ninguna'); sys.exit(bool(malas))
