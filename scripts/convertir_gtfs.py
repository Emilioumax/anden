"""Uso: python convertir_gtfs.py gtfs.zip carpeta_salida  (solo Metro CDMX)"""
import csv, io, json, re, sys, unicodedata, zipfile, itertools, os
z = zipfile.ZipFile(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
def leer(n): return csv.DictReader(io.TextIOWrapper(z.open(n + '.txt'), 'utf-8-sig'))
def slug(s): return re.sub(r'\W+', '-', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).strip('-')
def seg(h): a, b, c = map(int, h.split(':')); return a*3600 + b*60 + c
NOMBRES = {'Garibaldi y Lagunilla': 'Garibaldi/Lagunilla', 'Penón Viejo': 'Peñón Viejo',
 'Ferrería y Arena Ciudad de México': 'Ferrería/Arena Ciudad de México', 'La Villa y Basílica': 'La Villa-Basílica',
 'Niños Héroes y Poder Judicial CDMX': 'Niños Héroes/Poder Judicial CDMX', 'Zócalo': 'Zócalo/Tenochtitlan',
 'Etiopía y Plaza de la Transparencia': 'Etiopía/Plaza de la Transparencia', 'Viveros y Derechos Humanos': 'Viveros/Derechos Humanos'}
INICIO = dict(zip('1 2 3 4 5 6 7 8 9 A B 12'.split(), ['Observatorio','Cuatro Caminos','Indios Verdes','Martín Carrera','Politécnico',
 'El Rosario','El Rosario','Garibaldi/Lagunilla','Tacubaya','Pantitlán','Buenavista','Mixcoac']))
paradas = {s['stop_id']: s for s in leer('stops')}
def nombre(i): n = ' '.join(paradas[i]['stop_name'].split()); return NOMBRES.get(n, n)
rutas = {r['route_id']: r for r in leer('routes') if r['agency_id'] == 'METRO'}
viajes = {t['trip_id']: t['route_id'] for t in leer('trips') if t['route_id'] in rutas}
sec = {}
for f in leer('stop_times'):
    if f['trip_id'] in viajes: sec.setdefault(f['trip_id'], []).append((int(f['stop_sequence']), f['stop_id'], seg(f['arrival_time'])))
lineas, andenes, tramos, tiempos, orden = [], [], [], {}, {}
for tid, filas in sec.items():
    filas.sort(); lid = rutas[viajes[tid]]['route_short_name'].lstrip('L')
    if nombre(filas[0][1]) == INICIO[lid]: orden[lid] = (filas, rutas[viajes[tid]])
    for a, b in zip(filas, filas[1:]):
        tiempos.setdefault((lid, frozenset((nombre(a[1]), nombre(b[1])))), set()).add(b[2] - a[2])
for lid in INICIO:
    filas, r = orden[lid]; ns = [nombre(f[1]) for f in filas]
    lineas.append({'id': lid, 'color': '#' + r['route_color'], 'estaciones': [slug(n) for n in ns]})
    for i, (n, f) in enumerate(zip(ns, filas)):
        p = paradas[f[1]]
        andenes.append({'id': f'{lid}-{slug(n)}', 'linea': lid, 'estacion': slug(n), 'nombre': n, 'orden': i,
                        'lat': float(p['stop_lat']), 'lon': float(p['stop_lon'])})
    for a, b in zip(ns, ns[1:]):
        v = tiempos[(lid, frozenset((a, b)))]
        tramos.append({'de': f'{lid}-{slug(a)}', 'a': f'{lid}-{slug(b)}', 'segundos': round(sum(v)/len(v))})
est = {}
for a in andenes: est.setdefault(a['estacion'], {'id': a['estacion'], 'nombre': a['nombre'], 'andenes': []})['andenes'].append(a['id'])
trans = [{'de': a, 'a': b, 'segundos': 600 if e['id'] == 'atlalilco' else 300, 'estimado': True}
         for e in est.values() for a, b in itertools.combinations(e['andenes'], 2)]
for n, d in [('lineas', lineas), ('estaciones', list(est.values())), ('andenes', andenes), ('conexiones', {'tramos': tramos, 'transbordos': trans})]:
    json.dump(d, open(f'{out}/{n}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
assert (len(lineas), len(andenes), len(est), len(tramos)) == (12, 195, 163, 183), 'Cambiaron los totales: revisar'
print('OK', len(andenes), 'andenes,', len(est), 'estaciones,', len(tramos), 'tramos,', len(trans), 'transbordos')
