"""Genera src/data/mapa.json: plano esquemático propio (no a escala).
Uso: python scripts/crear_mapa.py   (desde la carpeta del proyecto)

TRAZO define cada línea con puntos en una cuadrícula. Los puntos con nombre son
estaciones; los que no, vueltas. Las demás estaciones se reparten entre ellos."""
import json, math, random, unicodedata
B = lambda x, y: (None, x, y)
TRAZO = {
 '1': [('observatorio',0,53),('tacubaya',4,49),B(18,35),('balderas',24,35),('salto-del-agua',32,35),('pino-suarez',40,35),('candelaria',49,35),('san-lazaro',55,35),B(59,35),B(69,45),('pantitlan',73,45)],
 '2': [('cuatro-caminos',-5,18),('tacuba',4,18),B(9,18),B(18,27),('hidalgo',24,27),('bellas-artes',32,27),('allende',36,27),('zocalo-tenochtitlan',40,31),('pino-suarez',40,35),('chabacano',40,49),('ermita',40,71),('tasquena',40,79)],
 '3': [('indios-verdes',42,0),('deportivo-18-de-marzo',38,4),('la-raza',28,14),B(24,18),('guerrero',24,22),('hidalgo',24,27),('balderas',24,35),('centro-medico',24,49),('zapata',24,65),B(14,75),('universidad',14,82)],
 '4': [('martin-carrera',49,4),('consulado',49,16),('morelos',49,29),('candelaria',49,35),('jamaica',49,49),('santa-anita',49,58)],
 '5': [('politecnico',28,-1),('instituto-del-petroleo',28,4),('la-raza',28,14),B(30,16),('consulado',49,16),B(58,16),('oceania',66,24),B(66,31),B(73,38),('pantitlan',73,45)],
 '6': [('el-rosario',4,4),('instituto-del-petroleo',28,4),('deportivo-18-de-marzo',38,4),('martin-carrera',49,4)],
 '7': [('el-rosario',4,4),('tacuba',4,18),('tacubaya',4,49),('mixcoac',4,65),('barranca-del-muerto',4,70)],
 '8': [('garibaldi-lagunilla',32,22),('bellas-artes',32,27),('salto-del-agua',32,35),B(32,41),('chabacano',40,49),('santa-anita',49,58),B(53,62),('atlalilco',53,78),('constitucion-de-1917',76,78)],
 '9': [('tacubaya',4,49),('centro-medico',24,49),('chabacano',40,49),('jamaica',49,49),B(69,49),('pantitlan',73,45)],
 'A': [('pantitlan',73,45),B(86,58),('la-paz',106,58)],
 'B': [('buenavista',18,22),('guerrero',24,22),('garibaldi-lagunilla',32,22),B(42,22),('morelos',49,29),('san-lazaro',55,35),('oceania',66,24),B(76,14),('ciudad-azteca',76,-10)],
 '12': [('mixcoac',4,65),('zapata',24,65),B(34,65),('ermita',40,71),('mexicaltzingo',45,71),B(46,71),('atlalilco',53,78),B(53,85),B(63,95),('tlahuac',100,95)],
}
U = 12                       # unidades de dibujo por celda
X0, Y0, ANCHO, ALTO = -11, -15, 122, 115   # marco en celdas
leer = lambda n: json.load(open(f'src/data/{n}.json', encoding='utf-8'))
lineas = {l['id']: l for l in leer('lineas')}
nombre = {e['id']: e['nombre'] for e in leer('estaciones')}
varias = {e['id'] for e in leer('estaciones') if len(e['andenes']) > 1}
px = lambda x, y: ((x - X0) * U, (y - Y0) * U)
dist = lambda a, b: math.hypot(a[0]-b[0], a[1]-b[1])

def redondear(pts, r=1.6*U, n=8):
    """Suaviza las vueltas con una curva corta."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        da, dc = dist(a, b), dist(b, c); k = min(r, da/2, dc/2)
        p = (b[0]+(a[0]-b[0])*k/da, b[1]+(a[1]-b[1])*k/da); q = (b[0]+(c[0]-b[0])*k/dc, b[1]+(c[1]-b[1])*k/dc)
        out += [((1-t)**2*p[0]+2*t*(1-t)*b[0]+t*t*q[0], (1-t)**2*p[1]+2*t*(1-t)*b[1]+t*t*q[1]) for t in (i/n for i in range(n+1))]
    return out + [pts[-1]]

pos, tramos = {}, {}
for lid, tr in TRAZO.items():
    orden = lineas[lid]['estaciones']; tramos[lid] = [None]*(len(orden)-1)
    for (_, x1, y1), (_, x2, y2) in zip(tr, tr[1:]):
        dx, dy = abs(x2-x1), abs(y2-y1); assert dx == 0 or dy == 0 or dx == dy, (lid, x1, y1, x2, y2)
    idx = [i for i, t in enumerate(tr) if t[0]]
    assert tr[0][0] == orden[0] and tr[-1][0] == orden[-1], lid
    for i, j in zip(idx, idx[1:]):
        p = redondear([px(x, y) for _, x, y in tr[i:j+1]])
        a, b = orden.index(tr[i][0]), orden.index(tr[j][0]); assert b > a, (lid, tr[i], tr[j])
        acum = [0]
        for u, v in zip(p, p[1:]): acum.append(acum[-1]+dist(u, v))
        def en(s):
            for k in range(1, len(p)):
                if s <= acum[k] or k == len(p)-1:
                    t = (s-acum[k-1])/((acum[k]-acum[k-1]) or 1); return (p[k-1][0]+(p[k][0]-p[k-1][0])*t, p[k-1][1]+(p[k][1]-p[k-1][1])*t)
        for k in range(b-a+1):
            e = orden[a+k]; q = en(acum[-1]*k/(b-a))
            if e in pos: assert dist(pos[e], q) < .5, (lid, e, pos[e], q)
            else: pos[e] = q
            if k:
                s0, s1 = acum[-1]*(k-1)/(b-a), acum[-1]*k/(b-a)
                tramos[lid][a+k-1] = [en(s0)] + [p[m] for m in range(len(p)) if s0 < acum[m] < s1] + [q]
assert set(pos) == set(nombre)

# Letrero de línea en cada terminal
# En estaciones donde terminan varias líneas, los letreros se acomodan a mano
MANO = {('6','el-rosario'):(-2.4,-1.2),('7','el-rosario'):(0,-3),('6','martin-carrera'):(2.4,-2.8),('4','martin-carrera'):(0,-2.8),('9','tacubaya'):(-2.3,-2.3),
        ('4','santa-anita'):(-1.2,2.8),('8','garibaldi-lagunilla'):(0,-2.8),('12','mixcoac'):(-2.8,0),
        ('1','pantitlan'):(2.6,-5),('5','pantitlan'):(5,-5),('9','pantitlan'):(2.6,-2.6),('A','pantitlan'):(5,-2.6)}
letreros = []
for lid, ts in tramos.items():
    o = lineas[lid]['estaciones']
    for e, a, b in ((o[0], ts[0][1], ts[0][0]), (o[-1], ts[-1][-2], ts[-1][-1])):
        d = dist(a, b); w = MANO.get((lid, e)) or ((b[0]-a[0])/d*2.6, (b[1]-a[1])/d*2.6)
        letreros.append([lid, round(b[0]+w[0]*U, 1), round(b[1]+w[1]*U, 1)])

# Etiquetas: se prueban posiciones y cortes de renglón hasta minimizar encimados
F = 13.5; ALTO_R = 14
def ancho(t): return sum({'i':.28,'l':.28,'j':.3,'t':.36,'f':.34,'r':.38,' ':.25,'/':.4,'m':.86,'M':.86,'w':.8,'I':.3,'-':.34}.get(c.lower() if c not in 'MI' else c, .66 if c.isupper() else .56) for c in unicodedata.normalize('NFC', t))*F
def cortes(n):
    n = n.replace('/', '/ ').split(); res = {(' '.join(n).replace('/ ', '/'),)}
    for a in range(1, len(n)):
        res.add((' '.join(n[:a]).replace('/ ', '/'), ' '.join(n[a:]).replace('/ ', '/')))
        for b in range(a+1, len(n)): res.add((' '.join(n[:a]).replace('/ ', '/'), ' '.join(n[a:b]).replace('/ ', '/'), ' '.join(n[b:]).replace('/ ', '/')))
    return sorted(res, key=lambda r: (len(r), max(map(ancho, r))))[:12]
seg = [(a, b) for ts in tramos.values() for t in ts for a, b in zip(t, t[1:])]
muestras = [(a[0]+(b[0]-a[0])*k/m, a[1]+(b[1]-a[1])*k/m) for a, b in seg for m in [max(1, int(dist(a, b)/4))] for k in range(m+1)]
FIJAS = {'cuitlahuac': 4, 'tacuba': 5}   # posición obligada (índice en la lista de opciones)
def alejado(c, q): return math.hypot(max(c[0]-q[0], 0, q[0]-c[2]), max(c[1]-q[1], 0, q[1]-c[3]))
def opciones(e):
    x, y = pos[e]; g = 11 if e in varias else 8.5; out = []
    for r in cortes(nombre[e]):
        k = 1.18 if e in varias else 1   # los transbordos van en negritas y más grandes al alejar
        w, h = max(map(ancho, r))*k, len(r)*ALTO_R*k; d = g*.72
        for n, (anc, cx, cy, pen) in enumerate((('start',x+g,y-h/2,0),('end',x-g-w,y-h/2,.5),('middle',x-w/2,y-g-3-h,1),('middle',x-w/2,y+g+2,1),
                                 ('start',x+d,y-d-h,1.5),('start',x+d,y+d,1.5),('end',x-d-w,y-d-h,2),('end',x-d-w,y+d,2))):
            if n != FIJAS.get(e, n): continue
            caja = (cx, cy, cx+w, cy+h); c = pen + (len(r)-1)*1.2
            c += 45*sum(caja[0]-3 < p[0] < caja[2]+3 and caja[1]-1 < p[1] < caja[3]+1 for p in muestras)
            c += 60*sum(caja[0]-6 < q[0] < caja[2]+6 and caja[1]-5 < q[1] < caja[3]+5 for s, q in pos.items() if s != e)
            c += 400*sum(alejado(caja, q[1:]) < 12.5 for q in letreros)
            propia = alejado(caja, (x, y))   # la estación más cercana al texto debe ser la suya
            c += sum(70 for s, q in pos.items() if s != e and alejado(caja, q) < propia + 7)
            if caja[0] < 4 or caja[1] < 4 or caja[2] > ANCHO*U-4 or caja[3] > ALTO*U-4: c += 500
            out.append((c, caja, anc, r))
    return sorted(out, key=lambda o: o[0])[:40]
ops = {e: opciones(e) for e in pos}
enc = lambda a, b: a[0]-7 < b[2] and b[0]-7 < a[2] and a[1]-1 < b[3] and b[1]-1 < a[3]
random.seed(7); mejor = None
for intento in range(400):
    sel = {e: ops[e][0] if intento == 0 else random.choice(ops[e][:6]) for e in pos}
    for vuelta in range(40):
        cambio = False; es = list(pos); random.shuffle(es)
        for e in es:
            cer = [sel[s][1] for s in pos if s != e and dist(pos[s], pos[e]) < 260]
            m = min(ops[e], key=lambda o: o[0]+600*sum(enc(o[1], c) for c in cer))
            if m is not sel[e]: sel[e] = m; cambio = True
        if not cambio: break
    tot = sum(o[0] for o in sel.values()) + 600*sum(enc(sel[a][1], sel[b][1]) for a in pos for b in pos if a < b)
    if mejor is None or tot < mejor[0]: mejor = (tot, dict(sel))
sel = mejor[1]
malas = [nombre[e] for e in pos if sel[e][0] > 20]; choques = [(a, b) for a in pos for b in pos if a < b and enc(sel[a][1], sel[b][1])]
print('costo', round(mejor[0]), '| etiquetas sobre algo:', malas, '| encimadas:', choques)
R = lambda v: round(v, 1)
est = {}
for e in lineas and pos:
    c, caja, anc, r = sel[e]; tx = caja[0] if anc == 'start' else caja[2] if anc == 'end' else (caja[0]+caja[2])/2
    est[e] = {'x': R(pos[e][0]), 'y': R(pos[e][1]), 'tx': R(tx), 'ty': R(caja[1]+F*.82), 'ancla': anc, 'renglones': list(r)}
json.dump({'ancho': ANCHO*U, 'alto': ALTO*U, 'renglon': ALTO_R, 'letra': F, 'estaciones': est, 'letreros': letreros,
           'tramos': {l: [' '.join(f'{R(x)},{R(y)}' for x, y in t) for t in ts] for l, ts in tramos.items()}},
          open('src/data/mapa.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
