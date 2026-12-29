"""Pruebas en un navegador real. Uso: python tests/navegador.py http://127.0.0.1:8123/
Necesita Playwright para Python y la app ya compilada y servida en esa dirección."""
import io, json, sys
from PIL import Image
from playwright.sync_api import sync_playwright
U = sys.argv[1]; fallas = []; M = json.load(open('src/data/mapa.json', encoding='utf-8')); EST = {e['id']: e for e in json.load(open('src/data/estaciones.json', encoding='utf-8'))}
def ok(que, si, extra=''):
    print(('  bien  ' if si else '  FALLA ') + que, extra if not si else ''); si or fallas.append(que)
CONTRASTE = '''()=>{const lum=c=>{const v=c.map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*v[0]+.7152*v[1]+.0722*v[2]};
 const rgb=s=>{const m=s.match(/[\\d.]+/g).map(Number);return{c:m.slice(0,3),a:m[3]??1}};const malos=[];
 for(const e of document.querySelectorAll('.app *')){if(e.closest('svg')||![...e.childNodes].some(n=>n.nodeType===3&&n.data.trim())||!e.getClientRects().length||e.closest('.oculto')||e.closest(':disabled')||e.closest('.toast'))continue;
  let p=e,f=null;while(p&&!f){const b=rgb(getComputedStyle(p).backgroundColor);if(b.a>.9)f=b.c;p=p.parentElement}
  const t=rgb(getComputedStyle(e).color).c,[x,y]=[lum(t),lum(f||[255,255,255])].sort((a,b)=>b-a),r=(x+.05)/(y+.05),st=getComputedStyle(e),g=parseFloat(st.fontSize)>=18.6&&+st.fontWeight>=700;
  if(r<(g?3:4.5))malos.push([e.textContent.trim().slice(0,24),e.className,+r.toFixed(2)])}return malos}'''
# Sobre la imagen el fondo cambia de un punto a otro: se quitan las letras, se toma una foto y se compara cada texto con lo que tiene detrás
def sobre_imagen(g):
    textos = g.evaluate('''()=>{const r=[];for(const e of document.querySelectorAll('.portada *')){if(e.closest('svg,.oculto,.boton,.linea')||![...e.childNodes].some(n=>n.nodeType===3&&n.data.trim()))continue;const s=getComputedStyle(e),q=[...e.childNodes].filter(n=>n.nodeType===3&&n.data.trim()).flatMap(n=>{const k=document.createRange();k.selectNodeContents(n);return[...k.getClientRects()]});for(const b of q)if(b.bottom>0&&b.top<innerHeight&&!(document.querySelector('.barra').checkVisibility()&&b.bottom>document.querySelector('.barra').getBoundingClientRect().top))r.push([e.textContent.trim().slice(0,22),[b.left,b.top,b.right,b.bottom],s.color.match(/[\\d.]+/g).map(Number).slice(0,3),parseFloat(s.fontSize)>=24||(parseFloat(s.fontSize)>=18.6&&+s.fontWeight>=700)])}return r}''')
    g.evaluate("c=>{const h=new CSSStyleSheet();h.replaceSync(c);document.adoptedStyleSheets=[h]}", '.portada *{color:transparent!important;text-shadow:none!important;text-decoration-color:transparent!important}.portada svg,.portada .parada::before{visibility:hidden!important}'); im = Image.open(io.BytesIO(g.screenshot())).convert('RGB'); g.evaluate('document.adoptedStyleSheets=[]'); k = im.width / g.viewport_size['width']; malos = []
    lum = lambda c: sum(p * (v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4) for p, v in zip((.2126, .7152, .0722), (x / 255 for x in c)))
    for t, (x0, y0, x1, y1), color, grande in textos:
        z = im.crop((max(0, int(x0 * k)), max(0, int(y0 * k)), min(im.width, int(x1 * k) + 1), min(im.height, int(y1 * k) + 1))); a = lum(color)
        r = sorted((max(a, l) + .05) / (min(a, l) + .05) for l in map(lum, z.resize((max(1, z.width // 4), max(1, z.height // 4)), Image.BOX).get_flattened_data())); peor = r[len(r) // 20]
        if peor < (3 if grande else 4.5): malos.append((t, round(peor, 2)))
    return malos
CHICOS = '''()=>[...document.querySelectorAll('.app button,.app a.aviso-corto,.barra a,summary')].filter(b=>b.getClientRects().length).map(b=>[b.textContent.trim().slice(0,20)||b.ariaLabel,b.getBoundingClientRect()]).filter(([,r])=>r.height<43.5||r.width<43.5).map(([t,r])=>[t,Math.round(r.width),Math.round(r.height)])'''
with sync_playwright() as p:
    b = p.chromium.launch()
    def nueva(almacen=None, cierres=None, vp=(390, 844), **k):
        c = b.new_context(viewport={'width': vp[0], 'height': vp[1]}, locale='es-MX', **k)
        if almacen: c.add_init_script("if(!sessionStorage.s){sessionStorage.s=1;" + ''.join(f"localStorage.setItem({json.dumps(q)},{json.dumps(v if isinstance(v, str) else json.dumps(v))});" for q, v in almacen.items()) + '}')
        g = c.new_page(); g.err = []
        g.on('pageerror', lambda e: g.err.append(str(e))); g.on('console', lambda m: m.type in ('error', 'warning') and 'cierres.json' not in str(m.location) and g.err.append(m.text))
        if cierres is not None: c.route('**/cierres.json', lambda r: r.fulfill(status=404) if cierres == 404 else r.fulfill(body=cierres if isinstance(cierres, str) else json.dumps(cierres), content_type='application/json'))
        g.goto(U); g.wait_for_selector('.cabeza'); return g
    def elegir(g, campo, texto):
        g.click(f'.parada.{campo}'); g.fill('#buscar-estacion', texto); g.keyboard.press('Enter'); g.wait_for_selector('.selector', state='detached')

    def ir(g, donde):
        if not g.is_visible('.barra'): g.click('[aria-label="Volver a Inicio"]')   # en la ruta la barra se quita
        g.click(f'.barra a[href="#{donde.lower()}"]'); g.wait_for_selector(f'.app.en-{donde.lower()}')
    def ver(g):
        g.click('.boton.amarillo'); g.wait_for_selector('.app.en-rutas')

    print('Primer uso'); g = nueva()
    g.click('text=Ver rutas'); ok('sin datos, pide el origen', g.inner_text('.selector h2') == '¿De dónde sales?')
    g.keyboard.press('Escape'); g.wait_for_selector('.selector', state='detached')
    elegir(g, 'origen', 'panti'); elegir(g, 'destino', 'universidad'); ver(g)
    ok('Pantitlán a Universidad', g.inner_text('.opciones button >> nth=0').split('\n')[1] == '41 min', g.inner_text('.opciones'))
    g.click('text=Guardar'); ir(g, 'Inicio'); g.reload(); ok('el viaje guardado sobrevive a recargar', g.locator('.viajes li').count() == 1 and g.locator('.viajes .fav').count() == 1)
    ir(g, 'Rutas'); ok('primero el tiempo', g.inner_text('.enorme [aria-hidden]') == '41 min' and 'Llegas a Universidad' in g.inner_text('.llegada'), g.inner_text('.llegada')); g.click('.datos button'); ok('otra ruta', g.inner_text('.enorme [aria-hidden]') == '48 min' and g.get_attribute('.opciones button >> nth=1', 'aria-pressed') == 'true'); g.click('text=Ver paso a paso'); g.wait_for_timeout(700); ok('baja al paso a paso', 0 <= g.locator('.pasos').bounding_box()['y'] < 200)
    ir(g, 'Inicio'); g.click('[aria-label="Invertir origen y destino"]'); ok('invertir', 'Universidad' in g.inner_text('.parada.origen'))
    elegir(g, 'destino', 'universidad'); ver(g); ok('misma estación avisa', 'misma estación' in g.inner_text('[role=alert]'))
    g.go_back(); g.wait_for_timeout(100); ok('botón atrás', g.locator('.en-inicio .enorme').count() == 1); ok('sin errores', not g.err, g.err)

    print('Buscador'); g = nueva()
    g.click('.parada.origen')
    for q, esperado in [('linea 7', 'El Rosario'), ('12', 'Mixcoac'), ('poder judicial', 'Niños Héroes/Poder Judicial CDMX'), ('GOMEZ', 'Gómez Farías'), ('flores', 'Ricardo Flores Magón'), ('b', 'Balbuena'), ('uam', 'UAM Azcapotzalco')]:
        g.fill('#buscar-estacion', q); ok(f'"{q}"', g.inner_text('.selector-lista ul >> nth=-1').split('\n')[0] == esperado, g.inner_text('.selector-lista ul >> nth=-1')[:60])
    g.fill('#buscar-estacion', 'zzz'); ok('sin resultados explica', 'No hay ninguna estación' in g.inner_text('.selector-lista')); g.keyboard.press('Enter'); ok('Enter sin resultados no hace nada', g.locator('.selector').count() == 1)

    print('Mapa'); g = nueva(has_touch=True); ir(g, 'Mapa'); g.wait_for_timeout(500)
    mal = []
    for i, e in M['estaciones'].items():   # toca cada estación en su lugar
        g.click('.buscador'); g.fill('#buscar-estacion', EST[i]['nombre']); g.keyboard.press('Enter'); g.wait_for_selector('.selector', state='detached')
        if g.inner_text('.hoja h2').replace('\u200b', '') != EST[i]['nombre']: mal.append(i)
    ok('las 163 fichas abren desde el buscador', not mal, mal)
    g2 = nueva(vp=(1700, 1500)); ir(g2, 'mapa'); g2.wait_for_timeout(500); mal = []; vistas = 0
    for i, e in M['estaciones'].items():
        g2.click('[aria-label="Ver toda la red"]'); g2.wait_for_timeout(420)
        r = g2.evaluate("""([x,y])=>{const s=document.querySelector('.mapa .plano'),v=s.viewBox.baseVal,b=s.getBoundingClientRect(),k=b.width/v.width,p=[b.left+(x-v.x)*k,b.top+(y-v.y)*k];return document.elementFromPoint(...p)?.closest('.plano')?p:null}""", [e['x'], e['y']])
        if not r: continue
        vistas += 1; g2.mouse.click(*r); g2.wait_for_selector('.hoja'); t = g2.inner_text('.hoja h2').replace('\u200b', '')
        if t != EST[i]['nombre']: mal.append((EST[i]['nombre'], t))
        g2.click('[aria-label="Cerrar la ficha"]')
    ok(f'tocar cada estación en el mapa ({vistas} de 163)', vistas > 155 and not mal and not g2.err, mal[:5])
    g.click('[aria-label="Cerrar la ficha"]'); g.wait_for_timeout(450)
    q = g.locator('.mapa .plano').bounding_box(); caja = lambda: [float(x) for x in g.get_attribute('.mapa .plano', 'viewBox').split()]
    for _ in range(9): g.mouse.move(20, 300); g.mouse.down(); g.mouse.move(370, 700, steps=3); g.mouse.up()
    v = caja(); ok('arrastrar lejos no pierde la red', v[0] + v[2] > 0 and v[1] + v[3] > 0, v)
    cdp = g.context.new_cdp_session(g); t = lambda k, d: cdp.send('Input.dispatchTouchEvent', {'type': k, 'touchPoints': [] if k == 'touchEnd' else [{'x': 195 - d, 'y': 400, 'id': 1}, {'x': 195 + d, 'y': 400, 'id': 2}]})
    g.click('[aria-label="Ver toda la red"]'); g.wait_for_timeout(450); a = caja()[2]; t('touchStart', 30); t('touchMove', 70); t('touchMove', 120); t('touchEnd', 0); g.wait_for_timeout(50); ok('pellizco acerca', caja()[2] < a * .5, (a, caja()[2]))
    g.mouse.move(195, 400); a = caja()[2]; g.mouse.wheel(0, 300); g.wait_for_timeout(50); ok('rueda aleja', caja()[2] > a)
    for l in range(12): g.click(f'.mapa-lineas button >> nth={l}')
    r = g.locator('.hoja').bounding_box(); ok('resaltar línea', g.locator('.recorre li').count() == 20 and r['width'] > 340 and r['height'] > 250, r); g.click('.recorre li >> nth=3 >> button'); ok('de la línea a la ficha', g.inner_text('.hoja h2') == 'Atlalilco' or g.locator('.ficha-est').count() == 1)
    g.click('text=Salir de aquí'); g.wait_for_timeout(50); ok('ficha a origen', g.evaluate('location.hash') == '#rutas' and 'Elige' not in g.inner_text('.parada.origen')); ok('sin errores', not g.err, g.err)

    print('Mapa: primera vista, giro y desplazamiento')
    dentro = '''()=>{const s=document.querySelector('.mapa .plano'),b=s.getBoundingClientRect();return [...s.querySelectorAll('.marcado circle:first-child')].every(c=>{const r=c.getBoundingClientRect();return r.left>=b.left&&r.right<=b.right&&r.top>=b.top+120&&r.bottom<=b.bottom-120})}'''
    centro = '''()=>{const s=document.querySelector('.mapa .plano'),b=s.getBoundingClientRect(),v=s.viewBox.baseVal;return [v.x+v.width/2,v.width/b.width]}'''
    g = nueva(); elegir(g, 'origen', 'cuatro'); elegir(g, 'destino', 'la paz'); ver(g); g.click('text=Ver mapa'); g.wait_for_timeout(500); ok('la primera vez que se abre, el mapa muestra la ruta completa', g.evaluate(dentro))
    g.set_viewport_size({'width': 844, 'height': 390}); g.wait_for_timeout(300); g.set_viewport_size({'width': 390, 'height': 844}); g.wait_for_timeout(300); ok('al girar y regresar, la ruta sigue completa', g.evaluate(dentro))
    libre = '''()=>{const h=document.querySelector('.hoja').getBoundingClientRect(),s=document.querySelector('.mapa').getBoundingClientRect(),t=document.querySelector('.mapa-arriba').getBoundingClientRect(),n=document.querySelector('.barra').getBoundingClientRect();return [...document.querySelectorAll('.mapa .marcado')].every(c=>{const r=c.getBoundingClientRect();return r.left>=h.right&&r.right<=s.right&&r.top>=t.bottom-4&&r.bottom<=n.top})}'''
    for w, h in ((698, 393), (844, 390), (640, 360), (914, 411), (932, 430)): g.set_viewport_size({'width': w, 'height': h}); g.wait_for_timeout(300); ok(f'acostado ({w}x{h}), el panel no tapa la ruta', g.evaluate(libre)); g.screenshot(path=f'/tmp/lado{w}.png')
    g.evaluate("document.documentElement.style.fontSize='130%'")
    for w, h in ((844, 390), (914, 411)): g.set_viewport_size({'width': w, 'height': h}); g.wait_for_timeout(300); ok(f'acostado con letra muy grande ({w}x{h}), el panel no tapa la ruta', g.evaluate(libre)); g.screenshot(path=f'/tmp/ladog{w}.png')
    g = nueva(); ir(g, 'mapa'); g.wait_for_timeout(400); a = g.evaluate(centro); g.set_viewport_size({'width': 844, 'height': 390}); g.wait_for_timeout(300); g.set_viewport_size({'width': 390, 'height': 844}); g.wait_for_timeout(300); b2 = g.evaluate(centro); ok('sin ruta, girar no mueve el mapa', abs(a[0] - b2[0]) < 5 and abs(a[1] - b2[1]) < .05, (a, b2))
    g.set_viewport_size({'width': 390, 'height': 500}); g.wait_for_timeout(200); c2 = g.evaluate(centro); ok('el teclado no cambia la escala', abs(c2[1] - b2[1]) < .01 and abs(c2[0] - b2[0]) < 2, (b2, c2))
    g = nueva(); ir(g, 'perfil'); g.evaluate('scrollTo(0,600)'); ir(g, 'avisos'); g.wait_for_timeout(60); ok('cada sección empieza arriba', g.evaluate('scrollY') == 0)

    print('Cierres')
    v = {'anden-viaje': {'origen': 'chapultepec', 'destino': 'balderas'}}
    g = nueva(v, {'actualizado': '2026-01-01', 'estaciones': ['Sevilla'], 'tramos': [{'linea': '1', 'de': 'Observatorio', 'a': 'Tacubaya'}]}); ok('inicio cuenta líneas afectadas', 'Una línea tiene' in g.inner_text('.tablero')); ver(g); g.click('summary'); ok('el tren pasa sin parar', 'el tren no para' in g.inner_text('.pasos'))
    ir(g, 'Avisos'); ok('avisa que la lista es vieja', 'puede estar desactualizada' in g.inner_text('main')); ok('detalle por línea', 'sin servicio de Observatorio a Tacubaya' in g.inner_text('.por-linea')); ir(g, 'Mapa'); g.wait_for_timeout(400); g.screenshot(path='/tmp/cierre.png'); ok('se marca en el mapa', g.locator('.mapa .est.cerrada').count() == 1 and g.locator('.mapa .cortado').count() == 1); ok('sin errores', not g.err, g.err)
    g = nueva({'anden-viaje': {'origen': 'sevilla', 'destino': 'balderas'}}, {'estaciones': ['Sevilla']}); ver(g); ok('origen cerrado avisa', 'Sevilla está cerrada' in g.inner_text('[role=alert]'))
    for malo in (404, 'no es json', '[]', 'null', '{"estaciones":["Xyz"],"avisos":[{"titulo":5}]}'):
        g = nueva(v, malo); ver(g); r = g.locator('.opciones button').count(); ir(g, 'Avisos'); ok(f'lista dañada ({str(malo)[:14]})', r >= 1 and not g.err, g.err)

    print('Datos guardados dañados o viejos')
    for x in ('no json', 'null', '[]', '5', '{}', '[null,5,[1,2],{"origen":3}]', '"x"'):
        g = nueva({k: x for k in ('anden-favs', 'anden-viaje', 'anden-recientes', 'anden-estaciones', 'anden-lugares', 'anden-ajustes')}); ok(f'abre con {x[:20]}', g.locator('.en-inicio .enorme').count() == 1 and not g.err, g.err)
    g = nueva({'anden-favs': [['Pantitlán', 'Niños Héroes'], {'origen': 'Zapata', 'destino': 'Tacuba'}, ['Pantitlán', 'Niños Héroes']]}); ok('conserva favoritos de versiones anteriores', g.locator('.viajes li').count() == 2, g.inner_text('.viajes'))

    print('Pantallas, contraste y botones')
    lleno = {'anden-favs': [['etiopia-plaza-de-la-transparencia', 'ninos-heroes-poder-judicial-cdmx'], ['ferreria-arena-ciudad-de-mexico', 'tlahuac']], 'anden-viaje': {'origen': 'etiopia-plaza-de-la-transparencia', 'destino': 'ferreria-arena-ciudad-de-mexico'}, 'anden-lugares': {'casa': 'etiopia-plaza-de-la-transparencia', 'trabajo': 'nezahualcoyotl', 'escuela': 'constitucion-de-1917'}, 'anden-estaciones': ['viveros-derechos-humanos']}
    for ancho, letra, modo in ((320, 1.3, 'claro'), (360, 1, 'oscuro'), (390, 1.15, 'claro'), (820, 1, 'claro'), (1366, 1, 'oscuro'), (1366, 1.3, 'claro')):
        g = nueva({**lleno, 'anden-ajustes': {'letra': letra, 'tema': modo}}, vp=(ancho, 700))
        for s in ('inicio', 'rutas', 'mapa', 'avisos', 'perfil'):
            g.evaluate(f"location.hash='{s}'"); g.wait_for_timeout(80)
            n = f'{s} a {ancho}px, letra {letra}, {modo}'
            ok(n + ': cabe', not g.evaluate("document.documentElement.scrollWidth>innerWidth||[...document.querySelectorAll('.pantalla')].some(m=>m.scrollWidth>m.clientWidth+1)"))
            m = g.evaluate(CONTRASTE); ok(n + ': contraste', not m, m[:4])
            if s in ('inicio', 'rutas'): m = sobre_imagen(g); ok(n + ': contraste sobre la imagen', not m, m[:5])
            m = g.evaluate(CHICOS); ok(n + ': botones', not m, m[:4])
        ok('sin errores', not g.err, g.err)

    print('Ubicación, compartir y sin internet')
    g = nueva(geolocation={'latitude': 19.4345, 'longitude': -99.1410}, permissions=['geolocation', 'clipboard-read', 'clipboard-write']); g.click('.parada.origen'); g.click('text=Estaciones cerca de mí'); g.wait_for_selector('.selector li small'); ok('estación más cercana', g.inner_text('.selector-lista li >> nth=0').startswith('Bellas Artes'), g.inner_text('.selector-lista li >> nth=0'))
    g.click('.selector-lista li >> nth=0 >> button'); elegir(g, 'destino', 'coyoacan'); ver(g); g.evaluate('navigator.share=undefined'); g.click('[aria-label="Compartir"]'); g.wait_for_timeout(80); t = g.evaluate('navigator.clipboard.readText()'); ok('compartir copia la ruta', t.startswith('Bellas Artes a Coyoacán en Metro') and 'dirección' in t, t)
    for nombre, soloGps, codigo, espera in (('sin red usa el GPS', True, 2, 'Bellas Artes'), ('sin permiso lo explica', False, 1, 'No diste permiso'), ('sin GPS ni red lo explica', False, 3, 'No se pudo obtener')):
        g = nueva(); g.evaluate("([s,c])=>{navigator.geolocation.getCurrentPosition=(si,no,o)=>setTimeout(()=>s&&o.enableHighAccuracy?si({coords:{latitude:19.4352,longitude:-99.1413}}):no({code:c}),30)}", [soloGps, codigo]); g.click('.parada.origen'); g.click('text=Estaciones cerca de mí'); g.wait_for_timeout(300); ok('ubicación: ' + nombre, espera in g.inner_text('.selector-lista')[:120], g.inner_text('.selector-lista')[:120])
    g = nueva(); g.evaluate("navigator.geolocation.getCurrentPosition=si=>setTimeout(()=>si({coords:{latitude:19.4352,longitude:-99.1413,accuracy:2000}}),30)"); g.click('.parada.origen'); g.click('text=Estaciones cerca de mí'); g.wait_for_timeout(300); t = g.inner_text('.selector-lista')
    ok('ubicación aproximada: lo dice, da seis opciones y no inventa distancias', 'ubicación aproximada' in t and g.locator('.selector-lista ul').first.locator('li').count() == 6 and 'línea recta' not in t, t[:200])
    g = nueva(); g.goto(g.url.split('#')[0] + '#perfil'); g.wait_for_timeout(200); g.click('text=Aviso de privacidad'); t = g.inner_text('dialog[open]'); ok('aviso de privacidad dentro de la app', 'No es una app oficial' in t and 'Borrar tus datos' in t); ok('sin desbordes en el aviso', g.evaluate("document.querySelector('dialog').scrollWidth<=innerWidth")); g.keyboard.press('Escape'); g.wait_for_timeout(200); ok('se cierra con Escape', not g.locator('dialog[open]').count())
    g = nueva(); g.evaluate('navigator.serviceWorker.ready'); g.wait_for_timeout(900); g.context.set_offline(True); g.reload(); g.wait_for_selector('.cabeza'); elegir(g, 'origen', 'tasque'); elegir(g, 'destino', 'azteca'); ver(g); ok('funciona sin internet', g.locator('.opciones button').count() >= 1 and not g.err, g.err)
    b.close()
print('\nFALLAS:', fallas or 'ninguna'); sys.exit(bool(fallas))
