"""Dice qué falta para enviar Andén a Google Play y a la App Store.
Uso: python scripts/revisar_tiendas.py            todo
     python scripts/revisar_tiendas.py --contacto  solo el contacto (lo usa la publicación del sitio)"""
import json, plistlib, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; faltan = []; mal = []; bien = 0
def ok(si, texto, lista=None):
    global bien
    if si: bien += 1
    else: (mal if lista is None else lista).append(texto)
leer = lambda f: (R / f).read_text(encoding='utf-8')

c = json.loads(leer('src/data/contacto.json'))
ok(len(c['responsable'].strip()) > 2, 'Tu nombre o el de tu negocio en src/data/contacto.json ("responsable")', faltan)
ok(re.fullmatch(r'[^@\s]+@[^@\s]+\.[a-z]{2,}', c['correo'].strip()), 'Un correo de contacto en src/data/contacto.json ("correo")', faltan)
if '--contacto' not in sys.argv:
    ok(re.fullmatch(r'https://\S+', c['sitio'].strip()), 'La dirección pública de tu sitio en src/data/contacto.json ("sitio"): ahí vivirán el aviso de privacidad y la página de ayuda', faltan)
for f in ('public/privacidad.html', 'public/soporte.html'):
    ok((R / f).exists() and (not c['correo'].strip() or c['correo'].strip() in leer(f)), f'{f} no tiene el contacto actual: ejecuta python scripts/crear_paginas.py')

if '--contacto' not in sys.argv:
    v = json.loads(leer('package.json'))['version']
    ok(f"'{v}'" in leer('src/datos.js') and f'anden-{v}' in leer('public/sw.js'), f'La versión {v} no coincide en src/datos.js y public/sw.js')
    ok(re.search(r"META = '[^']+', \d+, 36\b", leer('android/construir_apk.py')), 'Android: el paquete debe apuntar a la API 36')
    t = json.loads(leer('tienda/textos.json'))
    for campo, tope in (('nombre', 30), ('corta', 80), ('subtitulo', 30), ('promocional', 170), ('palabras', 100), ('descripcion', 4000)): ok(0 < len(t[campo]) <= tope, f'tienda/textos.json: "{campo}" tiene {len(t[campo])} caracteres y el tope es {tope}')
    ok('no está afiliada' in t['descripcion'] and 'https://www.metro.cdmx.gob.mx' in t['descripcion'], 'La descripción debe decir que la app no es oficial y enlazar la fuente')
    for f in ('google-play/ficha.txt', 'app-store/ficha.txt'): ok((R / 'tienda' / f).exists() and t['descripcion'] in leer(f'tienda/{f}'), f'tienda/{f} es anterior a los textos: ejecuta python scripts/crear_tienda.py listo-para-publicar')
    def png(f):
        d = (R / f).read_bytes()[:33] if (R / f).exists() else b'\0' * 33; return int.from_bytes(d[16:20], 'big'), int.from_bytes(d[20:24], 'big'), d[25] in (4, 6)
    for f, an, al in (('tienda/google-play/icono-512.png', 512, 512), ('tienda/google-play/grafico-1024x500.png', 1024, 500), ('ios/icono.png', 1024, 1024)):
        a, b, alfa = png(f); ok((a, b) == (an, al) and (not alfa or 'icono-512' in f), f'{f}: mide {a}x{b}, debe medir {an}x{al} y no tener transparencia')
    for d, patron, an, al, minimo in (('google-play', 'telefono-*.png', 1080, 1920, 4), ('app-store', 'iphone-6.9-*.png', 1320, 2868, 3), ('app-store', 'ipad-13-*.png', 2064, 2752, 3)):
        fs = sorted((R / 'tienda' / d / 'capturas').glob(patron)); ok(minimo <= len(fs) <= (8 if d == 'google-play' else 10), f'Capturas {patron}: hay {len(fs)}')
        for f in fs: a, b, alfa = png(f.relative_to(R)); ok((a, b) == (an, al) and not alfa, f'{f.name}: mide {a}x{b}, debe medir {an}x{al} y no tener transparencia')
    if (R / 'ios/Anden/Info.plist').exists() or list((R / 'ios').rglob('PrivacyInfo.xcprivacy')):
        for f in (R / 'ios').rglob('PrivacyInfo.xcprivacy'):
            p = plistlib.loads(f.read_bytes()); ok(p.get('NSPrivacyTracking') is False and not p.get('NSPrivacyCollectedDataTypes'), 'iPhone: el manifiesto de privacidad debe decir que no rastrea ni recopila')

print(f'{bien} revisiones correctas.')
if mal: print('\nPor corregir:'); [print(' -', x) for x in mal]
if faltan: print('\nFalta que tú lo pongas:'); [print(' -', x) for x in faltan]
if not mal and not faltan: print('Listo para enviar.')
sys.exit(bool(mal or faltan))
