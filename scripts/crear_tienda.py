"""Genera las fichas y las imágenes de tienda/ con las capturas reales de los simuladores. Necesita Playwright para Python y Pillow.
Las capturas están en la rama "capturas" de GitHub: las deja ahí la revisión para las tiendas.
Uso: python scripts/crear_tienda.py carpeta-de-capturas"""
import base64, json, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent; T = R / 'tienda'; REALES = Path(sys.argv[1])
t = json.loads((T / 'textos.json').read_text(encoding='utf-8'))
def ficha(ruta, campos):
    for n, v, tope in campos: assert len(v) <= tope, f'{n}: {len(v)} caracteres, el tope es {tope}'
    (T / ruta).write_text('\n\n'.join(f'=== {n} ({len(v)} de {tope}) ===\n{v}' for n, v, tope in campos) + '\n', encoding='utf-8')
ficha('google-play/ficha.txt', [('Nombre de la app', t['nombre'], 30), ('Descripción breve', t['corta'], 80), ('Descripción completa', t['descripcion'], 4000), ('Notas de la versión', t['novedades'], 500)])
ficha('app-store/ficha.txt', [('Nombre', t['nombre'], 30), ('Subtítulo', t['subtitulo'], 30), ('Texto promocional', t['promocional'], 170), ('Palabras clave', t['palabras'], 100), ('Descripción', t['descripcion'], 4000), ('Novedades', t['novedades'], 4000)])

b64 = lambda d: base64.b64encode(d).decode(); fuente = lambda n, w: f"@font-face{{font-family:Fira;font-weight:{w};src:url(data:font/woff;base64,{b64((R / f'src/fuentes/FiraSans-{n}.woff').read_bytes())})}}"
F = fuente('ExtraBold', 800) + fuente('Medium', 500)
MARCA = '<path d="M12 38 22 10M36 38 26 10" stroke="#fff" stroke-width="5.5" stroke-linecap="round" fill="none"/><path d="M17.5 29h13" stroke="#ffc91f" stroke-width="5" stroke-linecap="round" stroke-dasharray=".1 6.35" fill="none"/>'
FRANJA = 'background:radial-gradient(circle at 50% 50%,#d99f00 0 27%,transparent 31%) 50% 50%/{0}px {0}px repeat-x #ffc91f;height:{0}px'
ESCENAS = [('rutas', 'Tu ruta en Metro, paso a paso'), ('mapa', 'Las 12 líneas, con tu ruta marcada'), ('inicio', 'Funciona sin internet'), ('cerca', 'Encuentra estaciones cerca de ti'), ('avisos', 'Avisos y cierres con fecha y fuente')]
def lamina(b, titulo, captura, ancho, alto, salida):
    """Título arriba y, debajo, la pantalla real tal como salió del teléfono."""
    k = ancho / 1080; an, al = Image.open(captura).size; g = b.new_page(viewport={'width': ancho, 'height': alto})
    g.set_content(f'''<style>{F}*{{box-sizing:border-box;margin:0}}body{{width:{ancho}px;height:{alto}px;overflow:hidden;background:#2b3ff2;color:#fff;font-family:Fira;display:flex;flex-direction:column;align-items:center}}
      h1{{flex:none;display:grid;place-content:center;min-height:{(72+52+2*86*1.06)*k}px;font-weight:800;font-size:{86*k}px;line-height:1.06;letter-spacing:-.015em;text-align:center;text-wrap:balance;padding:{72*k}px {70*k}px {52*k}px}}
      .f{{flex:none;width:100%;{FRANJA.format(round(26*k))}}} .p{{flex:1;min-height:0;width:100%;background:#0c1230;display:grid;justify-items:center;align-items:start;padding-top:{52*k}px}} img{{display:block;border-radius:{44*k}px}}</style><h1>{titulo}</h1><div class=f></div><div class=p><img></div>''')
    g.evaluate("d=>{const i=document.querySelector('img');i.src=d;return i.decode()}", 'data:image/png;base64,' + b64(captura.read_bytes()))
    # Completa si cabe a buen tamaño; si no, se corta por abajo
    libre = g.evaluate("document.querySelector('.p').clientHeight") - 104 * k; w = libre * an / al
    if w < ancho * .64: w = ancho * .8
    g.evaluate('w=>{document.querySelector("img").style.width=w+"px"}', min(w, ancho * .9)); g.wait_for_timeout(200)
    salida.parent.mkdir(parents=True, exist_ok=True); g.screenshot(path=salida); g.close(); Image.open(salida).convert('RGB').save(salida)   # sin transparencia
with sync_playwright() as p:
    b = p.chromium.launch()
    for carpeta, ancho, alto, origen in (('google-play/capturas/telefono', 1080, 1920, 'android/'), ('app-store/capturas/iphone-6.9', 1320, 2868, 'iphone/iPhone-'), ('app-store/capturas/ipad-13', 2064, 2752, 'iphone/iPad-')):
        for i, (escena, titulo) in enumerate(ESCENAS, 1): lamina(b, titulo, REALES / f'{origen}{i}-{escena}.png', ancho, alto, T / f'{carpeta}-{i}-{escena}.png')
    # Gráfico destacado de Google Play: lo importante al centro, porque Google recorta las orillas
    g = b.new_page(viewport={'width': 1024, 'height': 500})
    g.set_content(f'''<style>{F}*{{margin:0;box-sizing:border-box}}body{{width:1024px;height:500px;overflow:hidden;background:#2b3ff2;color:#fff;font-family:Fira}}.t{{position:absolute;inset:0;display:grid;place-content:center;justify-items:center;text-align:center;gap:14px;padding-bottom:28px}}
      h1{{font-weight:800;font-size:104px;line-height:1;letter-spacing:-.02em;display:flex;align-items:center;gap:20px}}p{{font-weight:500;font-size:34px;line-height:1.25}}.f{{position:absolute;left:0;right:0;bottom:0;{FRANJA.format(32)}}}</style>
      <div class=t><h1><svg width="128" height="128" viewBox="6 5 36 36">{MARCA}</svg>Andén</h1><p>Rutas del Metro de la CDMX,<br>también sin internet</p></div><div class=f></div>''')
    g.wait_for_timeout(250); g.screenshot(path=T / 'google-play/grafico-1024x500.png'); Image.open(T / 'google-play/grafico-1024x500.png').convert('RGB').save(T / 'google-play/grafico-1024x500.png')
    b.close()
print('Fichas e imágenes listas en tienda/')
