"""Convierte archivos .class sencillos (javac --release 8) a classes.dex, el formato de Android.
Cada casilla de la pila de Java pasa a ser un registro. Solo admite lo que usa Andén: si aparece algo más, se detiene."""
import hashlib, struct, zlib

class Clase:
    def __init__(s, d):
        assert d[:4] == b'\xca\xfe\xba\xbe'; p = 8; n = struct.unpack_from('>H', d, p)[0]; p += 2; s.c = c = [None] * n; i = 1
        while i < n:
            t = d[p]; p += 1
            if t == 1: l = struct.unpack_from('>H', d, p)[0]; c[i] = d[p+2:p+2+l].decode('utf-8'); p += 2 + l
            elif t in (3, 4): c[i] = ('int', struct.unpack_from('>i', d, p)[0]); p += 4
            elif t in (7, 8): c[i] = ({7: 'clase', 8: 'texto'}[t], struct.unpack_from('>H', d, p)[0]); p += 2
            elif t in (9, 10, 11, 12): c[i] = ({9: 'campo', 10: 'metodo', 11: 'metodo', 12: 'nt'}[t], *struct.unpack_from('>HH', d, p)); p += 4
            else: raise ValueError(f'constante {t} no admitida')
            i += 1
        s.acceso, yo, base, ni = struct.unpack_from('>HHHH', d, p); p += 8; s.interfaces = [s.clase(x) for x in struct.unpack_from(f'>{ni}H', d, p)]; p += 2 * ni
        s.nombre, s.base = s.clase(yo), s.clase(base); s.campos, s.metodos = [], []
        for destino in (s.campos, s.metodos):
            k = struct.unpack_from('>H', d, p)[0]; p += 2
            for _ in range(k):
                a, n1, d1, na = struct.unpack_from('>HHHH', d, p); p += 8; cod = None
                for _ in range(na):
                    an, al = struct.unpack_from('>HI', d, p); p += 6
                    if c[an] == 'Code': cod = d[p:p+al]
                    p += al
                destino.append((a, c[n1], c[d1], cod))
    def clase(s, i): return s.c[s.c[i][1]]
    def ref(s, i):
        _, k, nt = s.c[i]; _, n, d = s.c[nt]; return desc(s.clase(k)), s.c[n], s.c[d]

desc = lambda n: n if n.startswith('[') else f'L{n};'
def firma(d):
    a, r = d[1:].split(')'); ps = []
    while a:
        k = 0
        while a[k] == '[': k += 1
        k = a.index(';', k) + 1 if a[k] == 'L' else k + 1
        ps.append(a[:k]); a = a[k:]
    return ps, r
mide = lambda ps: sum(2 if t in ('J', 'D') else 1 for t in ps)   # long y double ocupan dos registros
corta = lambda t: 'L' if t[0] in 'L[' else t
uleb = lambda n: bytes([n]) if n < 128 else bytes([n & 127 | 128]) + uleb(n >> 7)
def sleb(n):
    o = b''
    while True:
        b = n & 127; n >>= 7
        if (n == 0 and not b & 64) or (n == -1 and b & 64): return o + bytes([b])
        o += bytes([b | 128])

def traducir(k, acceso, d, code):
    """Devuelve (registros, entradas, salidas, instrucciones, intentos). Las instrucciones guardan símbolos hasta conocer los índices."""
    pila_max, loc_max, largo = struct.unpack_from('>HHI', code, 0); b = code[8:8+largo]; p = 8 + largo
    ne = struct.unpack_from('>H', code, p)[0]; tabla = [struct.unpack_from('>HHHH', code, p + 2 + 8*i) for i in range(ne)]
    ps, _ = firma(d); assert mide(ps) == len(ps); entradas = len(ps) + (0 if acceso & 8 else 1); libres = loc_max - entradas; total = libres + pila_max + entradas
    L = lambda i: total - entradas + i if i < entradas else i - entradas
    P = lambda i: libres + i
    assert total <= 256
    u1 = lambda i: b[i]; u2 = lambda i: struct.unpack_from('>H', b, i)[0]; s2 = lambda i: struct.unpack_from('>h', b, i)[0]
    sal, estado, pend, maxsal = {}, {}, [(0, ())], 0
    manejadores = {h: t for _, _, h, t in tabla}
    pend += [(h, ('A',)) for h in manejadores]
    cuatro = lambda *r: [r_ if r_ < 16 else (_ for _ in ()).throw(ValueError('registro > 15')) for r_ in r]
    mov = lambda t, a, o: [('w', (0x08 if t == 'A' else 0x02) | a << 8), ('w', o)]
    const = lambda r, v: [('w', 0x13 | r << 8), ('w', v & 0xffff)] if -32768 <= v < 32768 else [('w', 0x14 | r << 8), ('w', v & 0xffff), ('w', v >> 16 & 0xffff)]
    while pend:
        pc, pl = pend.pop()
        while True:
            if pc in estado:
                assert estado[pc] == pl or [x for x in estado[pc]] == [x for x in pl], (pc, estado[pc], pl); break
            estado[pc] = pl; o = u1(pc); n = 1; q = list(pl); h = len(q); out = []; fin = False; salto = None
            if o == 0: out = [('w', 0)]
            elif o == 1: out = const(P(h), 0); q.append('A')
            elif 2 <= o <= 8: out = const(P(h), o - 3); q.append('I')
            elif o == 9: out = [('w', 0x16 | P(h) << 8), ('w', 0)]; q += ['J', 'j']
            elif o == 0xb: out = const(P(h), 0); q.append('I')   # float 0
            elif o == 0x10: out = const(P(h), struct.unpack_from('b', b, pc+1)[0]); q.append('I'); n = 2
            elif o == 0x11: out = const(P(h), s2(pc+1)); q.append('I'); n = 3
            elif o in (0x12, 0x13):
                x = k.c[u1(pc+1) if o == 0x12 else u2(pc+1)]; n = 2 if o == 0x12 else 3
                if x[0] == 'int': out = const(P(h), x[1]); q.append('I')
                else: assert x[0] == 'texto'; out = [('w', 0x1a | P(h) << 8), ('s', k.c[x[1]])]; q.append('A')
            elif o in (0x15, 0x19) or 0x1a <= o <= 0x1d or 0x2a <= o <= 0x2d:
                t = 'A' if o == 0x19 or o >= 0x2a else 'I'; i = u1(pc+1) if o in (0x15, 0x19) else (o - 0x1a) % 16; n = 2 if o in (0x15, 0x19) else 1
                out = mov(t, P(h), L(i)); q.append(t)
            elif o in (0x36, 0x3a) or 0x3b <= o <= 0x3e or 0x4b <= o <= 0x4e:
                t = q.pop(); i = u1(pc+1) if o in (0x36, 0x3a) else (o - 0x3b) % 16; n = 2 if o in (0x36, 0x3a) else 1; out = mov(t, L(i), P(h-1))
            elif o == 0x2e: out = [('w', 0x44 | P(h-2) << 8), ('w', P(h-2) | P(h-1) << 8)]; q[-2:] = ['I']
            elif o == 0x53: out = [('w', 0x4d | P(h-1) << 8), ('w', P(h-3) | P(h-2) << 8)]; q[-3:] = []
            elif o == 0x57: q.pop(); out = [('w', 0)]
            elif o == 0x59: out = mov(q[-1], P(h), P(h-1)); q.append(q[-1])
            elif o in (0x7e, 0x80): out = [('w', (0x95 if o == 0x7e else 0x96) | P(h-2) << 8), ('w', P(h-2) | P(h-1) << 8)]; q[-2:] = ['I']
            elif o == 0x84:
                r, v = L(u1(pc+1)), struct.unpack_from('b', b, pc+2)[0]; out = [('w', 0xd8 | r << 8), ('w', r | (v & 255) << 8)]; n = 3
            elif 0x99 <= o <= 0x9e or o in (0xc6, 0xc7):
                cond = {0xc6: 0, 0xc7: 1}.get(o, o - 0x99); out = [('w', 0x38 + cond | P(h-1) << 8), ('j', pc + s2(pc+1), 1)]; q.pop(); n = 3; salto = pc + s2(pc+1)
            elif 0x9f <= o <= 0xa6:
                cond = o - 0x9f if o <= 0xa4 else o - 0xa5; x, y = cuatro(P(h-2), P(h-1)); out = [('w', 0x32 + cond | x << 8 | y << 12), ('j', pc + s2(pc+1), 1)]; q[-2:] = []; n = 3; salto = pc + s2(pc+1)
            elif o == 0xa7: out = [('w', 0x29), ('j', pc + s2(pc+1), 1)]; salto = pc + s2(pc+1); n = 3; fin = True
            elif o in (0xac, 0xb0): out = [('w', (0x0f if o == 0xac else 0x11) | P(h-1) << 8)]; fin = True
            elif o == 0xb1: out = [('w', 0x0e)]; fin = True
            elif o in (0xb4, 0xb5):
                f = k.ref(u2(pc+1)); t = f[2]; suf = {'I': 0, 'Z': 3}.get(t, 2); n = 3
                if o == 0xb4: x, = cuatro(P(h-1)); out = [('w', 0x52 + suf | x << 8 | x << 12), ('f', f)]; q[-1] = 'A' if suf == 2 else 'I'
                else: x, y = cuatro(P(h-1), P(h-2)); out = [('w', 0x59 + suf | x << 8 | y << 12), ('f', f)]; q[-2:] = []
            elif o in (0xb2, 0xb3):
                f = k.ref(u2(pc+1)); suf = {'I': 0, 'Z': 3}.get(f[2], 2); n = 3
                if o == 0xb2: out = [('w', 0x60 + suf | P(h) << 8), ('f', f)]; q.append('A' if suf == 2 else 'I')
                else: out = [('w', 0x67 + suf | P(h-1) << 8), ('f', f)]; q.pop()
            elif 0xb6 <= o <= 0xb9:
                m = k.ref(u2(pc+1)); a, r = firma(m[2]); na = mide(a) + (o != 0xb8); n = 5 if o == 0xb9 else 3
                privado = m[0] == desc(k.nombre) and any(x[1] == m[1] and x[2] == m[2] and x[0] & 2 for x in k.metodos)
                op = {0xb6: 0x74, 0xb8: 0x77, 0xb9: 0x78}.get(o) or (0x76 if m[1] == '<init>' or privado else 0x75)
                out = [('w', op | na << 8), ('m', m), ('w', P(h - na) if na else 0)]; maxsal = max(maxsal, na)
                if na: q[-na:] = []
                if r in ('J', 'D'): out.append(('w', 0x0b | P(len(q)) << 8)); q += [r, r.lower()]
                elif r != 'V': t = 'A' if r[0] in 'L[' else 'I'; out.append(('w', (0x0c if t == 'A' else 0x0a) | P(len(q)) << 8)); q.append(t)
            elif o == 0xbb: out = [('w', 0x22 | P(h) << 8), ('t', desc(k.clase(u2(pc+1))))]; q.append('A'); n = 3
            elif o in (0xbc, 0xbd):
                t = '[B' if o == 0xbc else '[' + desc(k.clase(u2(pc+1))); assert o == 0xbd or u1(pc+1) == 8; x, = cuatro(P(h-1)); out = [('w', 0x23 | x << 8 | x << 12), ('t', t)]; q[-1] = 'A'; n = 2 if o == 0xbc else 3
            elif o == 0xbe: x, = cuatro(P(h-1)); out = [('w', 0x21 | x << 8 | x << 12)]; q[-1] = 'I'
            elif o == 0xbf: out = [('w', 0x27 | P(h-1) << 8)]; fin = True
            elif o == 0xc0: out = [('w', 0x1f | P(h-1) << 8), ('t', desc(k.clase(u2(pc+1))))]; n = 3
            else: raise ValueError(f'instrucción {o:#x} no admitida')
            if pc in manejadores: out = [('w', 0x0d | P(0) << 8)] + out
            sal[pc] = out
            if salto is not None: pend.append((salto, tuple(q)))
            if fin: break
            pc += n; pl = tuple(q)
    dirs, x = {}, 0
    for pc in sorted(sal): dirs[pc] = x; x += len(sal[pc])
    ins = []
    for pc in sorted(sal):
        base = len(ins) + (1 if pc in manejadores else 0)
        for e in sal[pc]: ins.append(('w', dirs[e[1]] - base & 0xffff) if e[0] == 'j' else e)
    dir_de = lambda pc: dirs.get(pc, next((dirs[q] for q in sorted(sal) if q >= pc), len(ins)))
    intentos = [(dir_de(a), dir_de(z) - dir_de(a), k.clase(t) if t else None, dirs[h]) for a, z, h, t in tabla]
    return total, entradas, maxsal, ins, intentos

def crear(clases):
    clases = [Clase(d) for d in clases]; S, T, F, M = set(), set(), set(), set(); cuerpos = {}
    def metodo(m):
        M.add(m); T.add(m[0]); S.add(m[1]); a, r = firma(m[2]); T.update(a + [r]); S.add(corta(r) + ''.join(map(corta, a)))
    for k in clases:
        T.update([desc(k.nombre), desc(k.base), *map(desc, k.interfaces)])
        for a, n, d, _ in k.campos: F.add((desc(k.nombre), n, d))
        for a, n, d, cod in k.metodos:
            m = (desc(k.nombre), n, d); metodo(m)
            if cod is None: continue
            cuerpos[m] = traducir(k, a, d, cod)
            for t, *v in cuerpos[m][3]:
                if t == 's': S.add(v[0])
                if t == 't': T.add(v[0])
                if t == 'f': F.add(v[0])
                if t == 'm': metodo(v[0])
            for i in cuerpos[m][4]:
                if i[2]: T.add(desc(i[2]))
    for c, n, d in F: T.update([c, d]); S.add(n)
    S |= T; s16 = lambda x: x.encode('utf-16-be'); S = sorted(S, key=s16); si = {x: i for i, x in enumerate(S)}
    T = sorted(T, key=lambda t: si[t]); ti = {x: i for i, x in enumerate(T)}
    protos = sorted({(ti[firma(m[2])[1]], tuple(ti[a] for a in firma(m[2])[0])) for m in M}); pi = {x: i for i, x in enumerate(protos)}
    pr = lambda d: pi[(ti[firma(d)[1]], tuple(ti[a] for a in firma(d)[0]))]
    F = sorted(F, key=lambda f: (ti[f[0]], si[f[1]], ti[f[2]])); fi = {x: i for i, x in enumerate(F)}
    M = sorted(M, key=lambda m: (ti[m[0]], si[m[1]], pr(m[2]))); mi = {x: i for i, x in enumerate(M)}
    fijo = 0x70 + 4*len(S) + 4*len(T) + 12*len(protos) + 8*len(F) + 8*len(M) + 32*len(clases); datos = bytearray(); mapa = []
    pos = lambda: fijo + len(datos)
    def alinear():
        while pos() % 4: datos.append(0)
    cod_off = {}; alinear(); ini = pos()
    for m, (reg, ent, sale, ins, inten) in cuerpos.items():
        alinear(); cod_off[m] = pos()
        palabras = [v[0] & 0xffff if t == 'w' else {'s': si, 't': ti, 'f': fi, 'm': mi}[t][v[0]] for t, *v in ins]
        datos += struct.pack('<HHHHII', reg, ent, sale, len(inten), 0, len(palabras)) + struct.pack(f'<{len(palabras)}H', *palabras)
        if inten:
            if len(palabras) % 2: datos += b'\0\0'
            lista = uleb(len(inten)); offs = []
            for _, _, t, dr in inten: offs.append(len(lista)); lista += sleb(1) + uleb(ti[desc(t)]) + uleb(dr) if t else sleb(0) + uleb(dr)
            for (a, l, _, _), of in zip(inten, offs): datos += struct.pack('<IHH', a, l, of)
            datos += lista
    mapa.append((0x2001, len(cuerpos), ini)); alinear(); ini = pos(); listas = {}
    de_clase = {k.nombre: tuple(ti[desc(x)] for x in k.interfaces) for k in clases}
    for a in [a for _, a in protos] + list(de_clase.values()):
        if a and a not in listas: alinear(); listas[a] = pos(); datos += struct.pack(f'<I{len(a)}H', len(a), *a)
    if listas: mapa.append((0x1001, len(listas), ini))
    ini = pos(); soff = []
    for x in S:
        soff.append(pos()); u = b''.join(struct.pack('>H', c) and (bytes([c]) if 0 < c < 0x80 else bytes([0xc0 | c >> 6, 0x80 | c & 63]) if c < 0x800 else bytes([0xe0 | c >> 12, 0x80 | c >> 6 & 63, 0x80 | c & 63])) for c in struct.unpack(f'>{len(s16(x))//2}H', s16(x)))
        datos += uleb(len(s16(x)) // 2) + u + b'\0'
    mapa.append((0x2002, len(S), ini)); ini = pos(); defs = b''
    for k in clases:
        yo = desc(k.nombre); off = pos(); est = [c for c in k.campos if c[0] & 8]; assert all(c[2] not in 'IZ' or c[0] & 0x18 != 0x18 for c in k.campos)  # sin constantes numéricas: javac las copia donde se usan
        ins_ = [c for c in k.campos if not c[0] & 8]; directo = lambda m: m[1] == '<init>' or m[0] & 10
        dm, vm = [m for m in k.metodos if directo(m)], [m for m in k.metodos if not directo(m)]
        datos += uleb(len(est)) + uleb(len(ins_)) + uleb(len(dm)) + uleb(len(vm))
        for g in (est, ins_):
            ant = 0
            for i, a in sorted((fi[(yo, c[1], c[2])], c[0]) for c in g): datos += uleb(i - ant) + uleb(a); ant = i
        for g in (dm, vm):
            ant = 0
            for i, a, m in sorted((mi[(yo, c[1], c[2])], c[0] | (0x10000 if c[1] == '<init>' else 0), (yo, c[1], c[2])) for c in g): datos += uleb(i - ant) + uleb(a) + uleb(cod_off.get(m, 0)); ant = i
        defs += struct.pack('<8I', ti[yo], k.acceso & ~0x20, ti[desc(k.base)], listas.get(de_clase[k.nombre], 0), 0xffffffff, 0, off, 0)
    mapa.append((0x2000, len(clases), ini)); alinear(); mapoff = pos()
    o = 0x70; cab = [(0, 1, 0)]; secc = []
    for cod, lista, t in ((1, S, 4), (2, T, 4), (3, protos, 12), (4, F, 8), (5, M, 8), (6, clases, 32)): secc += [len(lista), o if lista else 0]; cab += [(cod, len(lista), o)] if lista else []; o += t*len(lista)
    todo = cab + mapa + [(0x1000, 1, mapoff)]; datos += struct.pack('<I', len(todo)) + b''.join(struct.pack('<HHII', t, 0, n, x) for t, n, x in todo)
    tablas = struct.pack(f'<{len(S)}I', *soff) + struct.pack(f'<{len(T)}I', *(si[t] for t in T))
    tablas += b''.join(struct.pack('<III', si[corta(T[r]) + ''.join(corta(T[a]) for a in ar)], r, listas.get(ar, 0)) for r, ar in protos)
    tablas += b''.join(struct.pack('<HHI', ti[c], ti[d], si[n]) for c, n, d in F) + b''.join(struct.pack('<HHI', ti[c], pr(d), si[n]) for c, n, d in M) + defs
    assert len(tablas) == fijo - 0x70
    resto = struct.pack('<IIIIII', fijo + len(datos), 0x70, 0x12345678, 0, 0, mapoff) + struct.pack('<12I', *secc) + struct.pack('<II', len(datos), fijo) + tablas + bytes(datos)
    con = hashlib.sha1(resto).digest() + resto
    return b'dex\n035\0' + struct.pack('<I', zlib.adler32(con)) + con
