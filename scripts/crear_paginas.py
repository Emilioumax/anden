"""Genera public/privacidad.html y public/soporte.html, que piden las tiendas. El texto y el contacto salen de src/data.
Uso: python scripts/crear_paginas.py"""
import html, json
from pathlib import Path
R = Path(__file__).resolve().parent.parent; lee = lambda n: json.loads((R / 'src/data' / f'{n}.json').read_text(encoding='utf-8')); e = html.escape
priv, con = lee('privacidad'), lee('contacto'); csp = (R / 'csp.js').read_text(encoding='utf-8').split('"')[1]
contacto = f'<p>{e(con["responsable"])}<br><a href="mailto:{e(con["correo"])}">{e(con["correo"])}</a></p>' if con['responsable'] and con['correo'] else '<!-- FALTA: responsable y correo en src/data/contacto.json -->'
def pagina(nombre, titulo, cuerpo):
    (R / 'public' / nombre).write_text(f'''<!doctype html>
<html lang="es-MX">
<head>
  <meta charset="utf-8">
  <meta http-equiv="Content-Security-Policy" content="{csp}">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{titulo} | Andén</title>
  <link rel="stylesheet" href="./privacidad.css">
</head>
<body>
  <p><a href="./">Volver a Andén</a></p>
{cuerpo}
</body>
</html>
''', encoding='utf-8')
seccion = lambda t, p: f'  <h2>{e(t)}</h2>\n  <p>{e(p)}</p>'
pagina('privacidad.html', 'Aviso de privacidad', '\n'.join(['  <h1>Aviso de privacidad de Andén</h1>', f'  <p>Vigente desde el {priv["vigente"]}.</p>', f'  <p>{e(priv["intro"])}</p>', *(seccion(*s) for s in priv['secciones']), '  <h2>Contacto</h2>', f'  {contacto}']))
PREGUNTAS = [
    ('¿Es la app oficial del Metro?', 'No. Andén es independiente y no tiene relación con el Sistema de Transporte Colectivo Metro ni con el Gobierno de la Ciudad de México.'),
    ('¿Funciona sin internet?', 'Sí. Las apps de Android y iPhone llevan todo incluido. La versión web funciona sin conexión después de abrirla una vez.'),
    ('¿Los tiempos son exactos?', 'No. Son aproximados: vienen de los horarios programados del GTFS de la Ciudad de México y no cuentan la espera del tren. Los transbordos son estimados.'),
    ('¿Avisa de cierres y retrasos?', 'Los cierres se revisan a mano y la app muestra la fecha de la última revisión. No hay información en vivo: antes de salir, confirma en los canales oficiales del Metro.'),
    ('¿Cómo borro mis datos?', 'En Perfil, toca “Borrar todos mis datos”.'),
]
pagina('soporte.html', 'Ayuda', '\n'.join(['  <h1>Ayuda de Andén</h1>', *(seccion(*p) for p in PREGUNTAS), '  <h2>Fuentes oficiales</h2>',
    '  <p><a href="https://www.metro.cdmx.gob.mx">Metro de la Ciudad de México</a><br><a href="https://datos.cdmx.gob.mx/dataset/gtfs">GTFS, Gobierno de la Ciudad de México</a></p>', '  <h2>Contacto</h2>', '  <p>Para reportar un error: en la app, abre Perfil y toca “Enviar reporte de error”.</p>', f'  {contacto}']))
print('Listas privacidad.html y soporte.html' + ('' if con['correo'] else ' (falta el contacto en src/data/contacto.json)'))
