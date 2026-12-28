"""Genera las fichas y las imágenes de tienda/ a partir de la app compilada. Necesita Playwright para Python y Pillow.
Uso: python scripts/crear_tienda.py listo-para-publicar"""
import base64, http.server, json, sys, threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent; T = R / 'tienda'; WEB = sys.argv[1]
t = json.loads((T / 'textos.json').read_text(encoding='utf-8'))
def ficha(ruta, campos):
    for n, v, tope in campos: assert len(v) <= tope, f'{n}: {len(v)} caracteres, el tope es {tope}'
    (T / ruta).write_text('\n\n'.join(f'=== {n} ({len(v)} de {tope}) ===\n{v}' for n, v, tope in campos) + '\n', encoding='utf-8')
ficha('google-play/ficha.txt', [('Nombre de la app', t['nombre'], 30), ('Descripción breve', t['corta'], 80), ('Descripción completa', t['descripcion'], 4000), ('Notas de la versión', t['novedades'], 500)])
ficha('app-store/ficha.txt', [('Nombre', t['nombre'], 30), ('Subtítulo', t['subtitulo'], 30), ('Texto promocional', t['promocional'], 170), ('Palabras clave', t['palabras'], 100), ('Descripción', t['descripcion'], 4000), ('Novedades', t['novedades'], 4000)])

class S(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=WEB, **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), S); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}/'
b64 = lambda d: base64.b64encode(d).decode(); fuente = lambda n, w: f"@font-face{{font-family:Fira;font-weight:{w};src:url(data:font/woff;base64,{b64((R / f'src/fuentes/FiraSans-{n}.woff').read_bytes())})}}"
F = fuente('ExtraBold', 800) + fuente('Medium', 500)
MARCA = '<path d="M12 38 22 10M36 38 26 10" stroke="#fff" stroke-width="5.5" stroke-linecap="round" fill="none"/><path d="M17.5 29h13" stroke="#ffc91f" stroke-width="5" stroke-linecap="round" stroke-dasharray=".1 6.35" fill="none"/>'
FRANJA = 'background:radial-gradient(circle at 50% 50%,#d99f00 0 27%,transparent 31%) 50% 50%/{0}px {0}px repeat-x #ffc91f;height:{0}px'
ESCENAS = [('rutas', 'Tu ruta en Metro, paso a paso'), ('mapa', 'Las 12 líneas, con tu ruta marcada'), ('inicio', 'Funciona sin internet'), ('cerca', 'Encuentra estaciones cerca de ti'), ('avisos', 'Avisos y cierres con fecha y fuente')]
VIAJE = json.dumps({'origen': 'pantitlan', 'destino': 'universidad'}); LUGARES = json.dumps({'casa': 'pantitlan', 'trabajo': 'universidad', 'escuela': None})
def captura(b, escena, ancho, alto, escala, iphone):
    c = b.new_context(viewport={'width': ancho, 'height': alto}, device_scale_factor=escala, locale='es-MX', timezone_id='America/Mexico_City', has_touch=True, is_mobile=ancho < 800, service_workers='block')
    c.add_init_script(f"try{{localStorage.setItem('anden-viaje',{json.dumps(VIAJE)});localStorage.setItem('anden-lugares',{json.dumps(LUGARES)});localStorage.setItem('anden-ajustes',JSON.stringify({{tema:'claro'}}))}}catch{{}}navigator.geolocation.getCurrentPosition=s=>s({{coords:{{latitude:19.4352,longitude:-99.1413,accuracy:20}}}})")
    g = c.new_page(); g.goto(U + '#' + ('inicio' if escena == 'cerca' else escena)); g.wait_for_selector('.cabeza, .mapa')
    if iphone: g.evaluate("document.documentElement.dataset.app='iphone'")
    if escena == 'cerca': g.click('.parada.origen'); g.click('text=Estaciones cerca de mí')
    g.wait_for_timeout(700); d = g.screenshot(); c.close(); return d
def lamina(b, titulo, escena, vista, iphone, ancho, alto, salida):
    k = ancho / 1080; margen = 80 * k
    g = b.new_page(viewport={'width': ancho, 'height': alto})
    g.set_content(f'''<style>{F}*{{box-sizing:border-box;margin:0}}body{{width:{ancho}px;height:{alto}px;overflow:hidden;background:#2b3ff2;color:#fff;font-family:Fira;display:flex;flex-direction:column}}
      h1{{font-weight:800;font-size:{96*k}px;line-height:1.05;letter-spacing:-.015em;padding:{100*k}px {margen}px {64*k}px;text-wrap:balance;max-width:{1000*k}px}}
      .f{{flex:none;{FRANJA.format(round(28*k))}}} .p{{flex:1;overflow:hidden;background:#fff}} img{{display:block;width:100%}}</style><h1>{titulo}</h1><div class=f></div><div class=p><img></div>''')
    # La pantalla se toma del alto exacto que queda libre, para que nada salga cortado
    g.wait_for_timeout(250); libre = g.evaluate("document.querySelector('.p').clientHeight"); img = captura(b, escena, vista, -(-libre * vista // ancho), ancho / vista, iphone)
    g.evaluate("d=>{const i=document.querySelector('img');i.src=d;return i.decode()}", 'data:image/png;base64,' + b64(img)); g.wait_for_timeout(100)
    salida.parent.mkdir(parents=True, exist_ok=True); g.screenshot(path=salida); g.close(); Image.open(salida).convert('RGB').save(salida)   # sin transparencia
with sync_playwright() as p:
    b = p.chromium.launch()
    for carpeta, ancho, alto, vista, iphone in (('google-play/capturas/telefono', 1080, 1920, 390, False), ('app-store/capturas/iphone-6.9', 1320, 2868, 440, True), ('app-store/capturas/ipad-13', 2064, 2752, 1032, True)):
        for i, (escena, titulo) in enumerate(ESCENAS, 1): lamina(b, titulo, escena, vista, iphone, ancho, alto, T / f'{carpeta}-{i}-{escena}.png')
    # Gráfico destacado de Google Play: lo importante al centro, porque Google recorta las orillas
    g = b.new_page(viewport={'width': 1024, 'height': 500})
    g.set_content(f'''<style>{F}*{{margin:0;box-sizing:border-box}}body{{width:1024px;height:500px;overflow:hidden;background:#2b3ff2;color:#fff;font-family:Fira}}.t{{position:absolute;inset:0;display:grid;place-content:center;justify-items:center;text-align:center;gap:14px;padding-bottom:28px}}
      h1{{font-weight:800;font-size:104px;line-height:1;letter-spacing:-.02em;display:flex;align-items:center;gap:20px}}p{{font-weight:500;font-size:34px;line-height:1.25}}.f{{position:absolute;left:0;right:0;bottom:0;{FRANJA.format(32)}}}</style>
      <div class=t><h1><svg width="128" height="128" viewBox="6 5 36 36">{MARCA}</svg>Andén</h1><p>Rutas del Metro de la CDMX,<br>también sin internet</p></div><div class=f></div>''')
    g.wait_for_timeout(250); g.screenshot(path=T / 'google-play/grafico-1024x500.png'); Image.open(T / 'google-play/grafico-1024x500.png').convert('RGB').save(T / 'google-play/grafico-1024x500.png')
    b.close()
print('Fichas e imágenes listas en tienda/')
