"""Genera todos los iconos a partir del mismo dibujo. Necesita Playwright para Python y Pillow. Uso: python scripts/crear_iconos.py"""
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
R = Path(__file__).resolve().parent.parent
MARCA = ('<path d="M12 38 22 10M36 38 26 10" stroke="#fff" stroke-width="5.5" stroke-linecap="round" fill="none"/>'
         '<path d="M17.5 29h13" stroke="#ffc91f" stroke-width="5" stroke-linecap="round" stroke-dasharray=".1 6.35" fill="none"/>')
# archivo: (lado, esquinas redondeadas o None sin fondo, escala de la marca)
ICONOS = {'public/icono-180.png': (180, 0, 1), 'public/icono-192.png': (192, 11, 1), 'public/icono-512.png': (512, 11, 1), 'public/icono-mascara.png': (512, 0, .72),
          'android/res/icono.png': (192, 11, 1), 'android/res/icono_frente.png': (432, None, .587), 'ios/icono.png': (1024, 0, 1),
          'tienda/google-play/icono-512.png': (512, 0, 1)}
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page()
    for f, (lado, radio, k) in ICONOS.items():
        fondo = '' if radio is None else f'<rect width="48" height="48" rx="{radio}" fill="#2b3ff2"/>'
        g.set_viewport_size({'width': lado, 'height': lado})
        g.set_content(f'<body style="margin:0"><svg style="display:block" width="{lado}" height="{lado}" viewBox="0 0 48 48">{fondo}<g transform="translate(24 24) scale({k}) translate(-24 -24)">{MARCA}</g></svg>')
        g.screenshot(path=R / f, omit_background=True)
    b.close()
Image.open(R / 'ios/icono.png').convert('RGB').save(R / 'ios/icono.png')   # la App Store no acepta iconos con transparencia
