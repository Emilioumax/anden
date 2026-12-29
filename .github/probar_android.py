"""Recorre Andén en un Android 16 simulado con toques reales. La app sale del mismo AAB que se sube a Google Play."""
import html, re, subprocess, sys, time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
C = Path('capturas'); C.mkdir(exist_ok=True); fallas = []
def adb(*a, bytes_=False, veces=5):
    for _ in range(veces):   # el emulador se desconecta por momentos
        r = subprocess.run(['adb', *a], capture_output=True)
        if r.returncode == 0 or b'offline' not in r.stderr and b'no devices' not in r.stderr: break
        time.sleep(3); subprocess.run(['adb', 'wait-for-device'], timeout=60)
    return r.stdout if bytes_ else r.stdout.decode(errors='replace')
def foto(n): time.sleep(1.5); (C / f'{n}.png').write_bytes(adb('exec-out', 'screencap', '-p', bytes_=True))
ultimo = ''
def nodos():
    global ultimo
    adb('shell', 'rm', '-f', '/sdcard/v.xml'); aviso = adb('shell', 'uiautomator dump /sdcard/v.xml 2>&1'); t = adb('shell', 'cat /sdcard/v.xml 2>&1'); sal = []
    for n in re.findall(r'<node (?:[^">]|"[^"]*")*>', t):   # a mano: el volcado no siempre es XML válido
        a = {k: html.unescape(v) for k, v in re.findall(r'([\w-]+)="([^"]*)"', n)}
        x0, y0, x1, y1 = map(int, re.findall(r'-?\d+', a.get('bounds', '[0,0][0,0]')))
        for s in {a.get('text', ''), a.get('content-desc', '')}:
            if s and x1 > x0 and y1 > y0: sal.append((s, (x0 + x1) // 2, (y0 + y1) // 2, (x1 - x0) * (y1 - y0)))
    ultimo = f'{aviso.strip()[:150]} | {len(t)} letras | {[s[0][:40] for s in sal[:14]]}'
    return sal
def busca(texto, seg=30):
    fin, b = time.time() + seg, texto.lower()
    while time.time() < fin:
        for igual in (lambda t: t == b, lambda t: t.startswith(b), lambda t: b in t):
            h = [n for n in nodos() if igual(n[0].lower())]
            if h: return min(h, key=lambda n: n[3])
        time.sleep(1)
    raise AssertionError(f'no apareció "{texto}". Se veía: {ultimo}')
def toca(texto, seg=30): _, x, y, _ = busca(texto, seg); adb('shell', 'input', 'tap', str(x), str(y)); time.sleep(1.2)
def atras(): adb('shell', 'input', 'keyevent', '4'); time.sleep(1.5)
def foco(): return ' '.join(re.findall(r'mCurrentFocus=.*', adb('shell', 'dumpsys', 'window')))
def abre(): print(' '.join(adb('shell', 'am', 'start', '-W', '-n', 'mx.anden.app/.Principal').split())); time.sleep(4)
def cierra(): adb('shell', 'am', 'force-stop', 'mx.anden.app'); time.sleep(1)
def sin_arbol(): return len(nodos()) <= 1   # solo el título, aunque la pantalla se vea bien
def paso(nombre, f):
    for vez in (1, 2):
        try: f(); print('  bien ', nombre, flush=True); return
        except Exception as e:
            # Error de Chromium anterior a la 150: marca una zona como vacía hasta que la app se reinicia
            if vez == 1 and sin_arbol(): print('        el visor web dejó de describir la pantalla; se reinicia la app y se repite:', nombre, flush=True); foto('visor-' + re.sub(r'\W+', '-', nombre)); cierra(); abre(); continue
            fallas.append(nombre); print('  FALLA', nombre, '|', e, flush=True); foto('falla-' + re.sub(r'\W+', '-', nombre)); return
def cierto(c, m): assert c, m

def estacion(campo, letras, nombre):
    toca(campo); toca('estación o línea'); adb('shell', 'input', 'text', letras); time.sleep(1.5); toca(nombre)
def viaje():
    toca('Rutas'); estacion('Sales de', 'panti', 'Pantitlán'); estacion('Llegas a', 'univ', 'Universidad'); busca('41 min'); foto('1-rutas')
def compartir():
    toca('Compartir'); time.sleep(3); f = foco(); foto('7-compartir'); cierto('mx.anden.app' not in f, f); atras(); busca('41 min')
def ubicacion():
    toca('Inicio'); toca('Sales de'); toca('Estaciones cerca'); foto('8-permiso'); toca('While using the app'); t = time.time()
    try: busca('aproximada', 75)
    finally: foto('4-cerca')
    cierto(any(e in n[0] for n in nodos() for e in ('Bellas Artes', 'Allende', 'San Juan de Letrán', 'Hidalgo', 'Zócalo')), 'las estaciones no son las cercanas'); print('        tardó', round(time.time() - t), 's')
def privacidad():
    toca('Perfil'); adb('shell', 'input', 'swipe', '500', '1700', '500', '200', '200'); adb('shell', 'input', 'swipe', '500', '1700', '500', '200', '200'); time.sleep(1.5); toca('Aviso de privacidad'); busca('Qué guarda'); foto('9-privacidad')
    atras(); busca('Versión 1'); atras(); busca('¿A dónde vas?')

# Siempre a las 10:30 de la mañana en la Ciudad de México: así el resultado no cambia según la hora en que se pruebe
dia = datetime.now(ZoneInfo('America/Mexico_City')).replace(hour=10, minute=30, second=0)
for k in ('auto_time', 'auto_time_zone'): adb('shell', 'settings', 'put', 'global', k, '0')
adb('shell', 'cmd', 'alarm', 'set-timezone', 'America/Mexico_City'); adb('shell', 'cmd', 'alarm', 'set-time', str(int(dia.timestamp() * 1000))); print('Hora del celular:', adb('shell', 'date').strip())
adb('install', 'prueba.apk'); adb('logcat', '-c'); adb('emu', 'geo', 'fix', '-99.1413', '19.4352')
permisos = set(re.findall(r'android\.permission\.\w+', adb('shell', 'dumpsys', 'package', 'mx.anden.app'))); print('Permisos:', permisos or 'ninguno'); print('Visor web:', ' '.join(re.findall(r'Current WebView package.*', adb('shell', 'dumpsys', 'webviewupdate'))))
abre()
paso('abre en Inicio', lambda: (busca('¿A dónde vas?', 60), foto('3-inicio')))
paso('solo pide ubicación aproximada', lambda: cierto(permisos == {'android.permission.ACCESS_COARSE_LOCATION'}, permisos))
paso('viaje de Pantitlán a Universidad', viaje)
paso('compartir', compartir)
paso('ruta en el mapa', lambda: (toca('Ver paso a paso'), time.sleep(2), adb('shell', 'input', 'swipe', '500', '1500', '500', '900', '400'), time.sleep(1), toca('Ver mapa'), busca('Pantitlán a Universidad'), foto('2-mapa')))
paso('avisos', lambda: (toca('Avisos'), busca('no es una app oficial'), foto('5-avisos')))
paso('ubicación aproximada', ubicacion)
paso('atrás cierra el buscador', lambda: (atras(), busca('¿A dónde vas?')))
paso('privacidad y atrás', privacidad)
def giro():
    adb('shell', 'settings', 'put', 'system', 'accelerometer_rotation', '0'); adb('shell', 'settings', 'put', 'system', 'user_rotation', '1'); time.sleep(3); foto('a-acostado'); toca('Mapa'); time.sleep(1); foto('a-acostado-mapa'); toca('Inicio'); adb('shell', 'settings', 'put', 'system', 'user_rotation', '0'); time.sleep(2)
paso('girar', giro)
paso('modo oscuro', lambda: (adb('shell', 'cmd', 'uimode', 'night', 'yes'), time.sleep(4), busca('¿A dónde vas?'), foto('b-oscuro')))
paso('atrás desde Inicio sale de la app', lambda: (atras(), cierto('mx.anden.app' not in foco(), foco())))
paso('recuerda el viaje al volver a abrir', lambda: (cierra(), abre(), busca('Universidad')))
cierres = adb('logcat', '-d', '-b', 'crash')
paso('sin cierres inesperados', lambda: cierto('mx.anden.app' not in cierres, cierres[-1500:]))
print('FALLAS:', fallas or 'ninguna'); sys.exit(bool(fallas))
