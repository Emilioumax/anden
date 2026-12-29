"""Relee un APK desde cero y comprueba firma v2, alineación, manifiesto, código y reglas de seguridad. Uso: python android/revisar_apk.py Anden.apk [-v]"""
import hashlib, struct, sys, zipfile, zlib
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
d = open(sys.argv[1], 'rb').read(); z = zipfile.ZipFile(sys.argv[1]); U = struct.unpack_from
# --- firma
e = d.rindex(b'PK\5\6'); cd = U('<I', d, e + 16)[0]; assert d[cd-16:cd] == b'APK Sig Block 42'; t = U('<Q', d, cd - 24)[0]; ini = cd - t - 8; assert U('<Q', d, ini)[0] == t
l, i = U('<QI', d, ini + 8); assert i == 0x7109871a; v = d[ini + 20:ini + 16 + l]
def lp(b, p=0): n = U('<I', b, p)[0]; assert p + 4 + n <= len(b); return b[p+4:p+4+n], p + 4 + n
signer = lp(lp(v)[0])[0]; datos, p = lp(signer); firmas, p = lp(signer, p); pub, p = lp(signer, p); assert p == len(signer)
f = lp(firmas)[0]; assert U('<I', f)[0] == 0x103; dig, q = lp(datos); certs, q = lp(datos, q); cert = x509.load_der_x509_certificate(lp(certs)[0]); cert.public_key().verify(lp(f, 4)[0], datos, padding.PKCS1v15(), hashes.SHA256())
eocd = bytearray(d[e:]); eocd[16:20] = struct.pack('<I', ini); tr = [s[k:k+(1<<20)] for s in (d[:ini], d[cd:e], bytes(eocd)) for k in range(0, len(s), 1<<20)]
assert lp(lp(dig)[0], 4)[0] == hashlib.sha256(b'\x5a' + struct.pack('<I', len(tr)) + b''.join(hashlib.sha256(b'\xa5' + struct.pack('<I', len(x)) + x).digest() for x in tr)).digest(); print('firma v2: bien')
for x in z.infolist():
    if x.compress_type == 0: n, ex = U('<HH', d, x.header_offset + 26); assert (x.header_offset + 30 + n + ex) % 4 == 0, x.filename
print('alineación: bien')
# --- manifiesto
def cad(b, p):
    _, hs, _, n, _, fl, st, _ = U('<HHIIIIII', b, p); o = U(f'<{n}I', b, p + hs); assert not fl & 256; return [b[p+st+x+2:p+st+x+2+2*U('<H', b, p+st+x)[0]].decode('utf-16-le') for x in o]
b = z.read('AndroidManifest.xml'); assert U('<HHI', b) == (3, 8, len(b)); p = 8; niv = 0
while p < len(b):
    ty, hs, sz = U('<HHI', b, p)
    if ty == 1: S = cad(b, p)
    if ty == 0x102:
        nm, n = U('<I', b, p+20)[0], U('<H', b, p+28)[0]; at = [U('<IIIHBBI', b, p+36+20*k) for k in range(n)]; ids = [a[1] for a in at if a[0] != 0xffffffff]; assert ids == sorted(ids)
        if '-v' in sys.argv: print('  ' * niv + S[nm], {S[a[1]]: S[a[6]] if a[5] == 3 else hex(a[6]) for a in at})
        niv += 1
    if ty == 0x103: niv -= 1
    p += sz
assert p == len(b) and niv == 0; print('manifiesto: bien')
# --- código
x = z.read('classes.dex'); assert x[:8] == b'dex\n035\0' and U('<I', x, 8)[0] == zlib.adler32(x[12:]) and x[12:32] == hashlib.sha1(x[32:]).digest() and U('<I', x, 32)[0] == len(x)
def ul(p):
    r = s = 0
    while True:
        c = x[p]; p += 1; r |= (c & 127) << s; s += 7
        if c < 128: return r, p
def sl(p):
    r = s = 0
    while True:
        c = x[p]; p += 1; r |= (c & 127) << s; s += 7
        if c < 128: return (r - (1 << s) if c & 64 else r), p
ns, so, nt, to, np_, po, nf, fo, nm, mo, nc, co = U('<12I', x, 56)
def st(i): n, p = ul(U('<I', x, so + 4*i)[0]); return x[p:x.index(b'\0', p)].decode('utf-8')
ty = lambda i: st(U('<I', x, to + 4*i)[0])
def proto(i): _, r, a = U('<3I', x, po + 12*i); return [ty(k) for k in U(f"<{U('<I', x, a)[0]}H", x, a + 4)] if a else [], ty(r)
met = lambda i: (lambda c, p, n: (ty(c), st(n), *proto(p)))(*U('<HHI', x, mo + 8*i)); cam = lambda i: (lambda c, t, n: (ty(c), st(n), ty(t)))(*U('<HHI', x, fo + 8*i))
for n, f_ in ((ns, st), (nt, ty)): v = [f_(i) for i in range(n)]; assert v == sorted(set(v), key=lambda s: s.encode('utf-16-be'))
TAM = {**{o: 1 for o in (0, 0x0a, 0x0c, 0x0d, 0x0e, 0x0f, 0x11, 0x21, 0x27)}, **{o: 2 for o in (0x02, 0x08, 0x13, 0x1a, 0x1f, 0x22, 0x23, 0x29, 0x44, 0x4d, 0x95, 0x96, 0xd8, *range(0x32, 0x3e), *range(0x52, 0x6e))}, 0x14: 3, 0x0b: 1, 0x16: 2, **{o: 3 for o in range(0x74, 0x79)}}
OBJ = lambda t: t not in ('I', 'Z', '0', 'F', 'J', 'D', 'j', 'd')   # las minúsculas son la segunda mitad de long y double
def revisar(quien, est, off, params, ret):
    reg, ent, sale, ti, _, n = U('<HHHHII', x, off); w = U(f'<{n}H', x, off + 16); r0 = [None] * reg; r0[reg - ent:] = params; assert len(params) == ent
    man = []; tp = off + 16 + 2*n + (n % 2) * 2
    for k in range(ti):
        a, c, h = U('<IHH', x, tp + 8*k); s, p = sl(tp + 8*ti + h); assert s in (0, 1) and a + c <= n; t = '*'
        if s: t, p = ul(p); t = ty(t)
        man.append((a, a + c, t, ul(p)[0]))
    vis, pend = {}, [(0, r0, None)]; ini = set(); pc = 0
    while pc < n: ini.add(pc); pc += TAM[w[pc] & 255]
    assert pc == n
    while pend:
        pc, r, res = pend.pop()
        while True:
            assert pc in ini, (quien, pc); r = list(r)
            if pc in vis:
                m = [a if a == b else ('0' if a == b else a if b == '0' and a and OBJ(a) else b if a == '0' and b and OBJ(b) else 'I' if {a, b} <= {'I', 'Z', '0'} else 'L?' if a and b and OBJ(a) and OBJ(b) and '!' not in a + b else None) for a, b in zip(vis[pc], r)]
                if m == vis[pc]: break
                r = m
            vis[pc] = list(r); i = w[pc]; o, A = i & 255, i >> 8; B4, C4 = i >> 8 & 15, i >> 12; sig = pc + TAM[o]; nuevo = None
            for a, c, t, h in man:
                if a <= pc < c: pend.append((h, r, ('exc', t)))
            u = lambda k: (r[k] if r[k] else (_ for _ in ()).throw(AssertionError((quien, pc, hex(o), 'registro sin valor', k))))
            def obj(k): assert OBJ(u(k)) or r[k] == '0', (quien, pc, k, r[k]); return r[k]
            def ent_(k): assert not OBJ(u(k)) and r[k] not in 'JDjd', (quien, pc, k, r[k])
            sj = lambda v: v - 65536 if v > 32767 else v
            if o == 0x0e: assert ret == 'V'; break
            if o == 0x0f: ent_(A); assert ret in 'IZ'; break
            if o == 0x11: t = obj(A); assert OBJ(ret) and '!' not in t; break
            if o == 0x27: obj(A); break
            if o == 0x29: pc += sj(w[pc+1]); continue
            if o == 0x08: r[A] = obj(w[pc+1])
            elif o == 0x02: ent_(w[pc+1]); r[A] = r[w[pc+1]]
            elif o == 0x13: r[A] = '0' if w[pc+1] == 0 else 'I'
            elif o == 0x14: r[A] = 'I'
            elif o == 0x16: assert w[pc+1] == 0; r[A:A+2] = ['J', 'j']
            elif o == 0x1a: st(w[pc+1]); r[A] = 'Ljava/lang/String;'
            elif o == 0x1f: obj(A); r[A] = ty(w[pc+1])
            elif o == 0x22: r[A] = f'!{pc}' + ty(w[pc+1])
            elif o == 0x23: ent_(C4); r[B4] = ty(w[pc+1])
            elif o == 0x21: assert obj(C4)[0] == '['; r[B4] = 'I'
            elif o == 0x44: assert obj(w[pc+1] & 255) == '[I'; ent_(w[pc+1] >> 8); r[A] = 'I'
            elif o == 0x4d: obj(A); assert obj(w[pc+1] & 255)[0] == '['; ent_(w[pc+1] >> 8)
            elif o in (0x95, 0x96): ent_(w[pc+1] & 255); ent_(w[pc+1] >> 8); r[A] = 'I'
            elif o == 0xd8: ent_(w[pc+1] & 255); r[A] = 'I'
            elif 0x32 <= o <= 0x37: u(B4), u(C4); pend.append((pc + sj(w[pc+1]), r, None))
            elif 0x38 <= o <= 0x3d: u(A); pend.append((pc + sj(w[pc+1]), r, None))
            elif 0x52 <= o <= 0x5f:
                c, nom, t = cam(w[pc+1]); obj(C4); suf = {'I': 0, 'Z': 3}.get(t, 2); assert (o - 0x52) % 7 == suf, (quien, pc, t)
                if o < 0x59: r[B4] = t
                else: (obj if suf == 2 else ent_)(B4); assert '!' not in str(r[B4])
            elif 0x60 <= o <= 0x6d:
                c, nom, t = cam(w[pc+1]); suf = {'I': 0, 'Z': 3}.get(t, 2); assert (o - 0x60) % 7 == suf, (quien, pc, t)
                if o < 0x67: r[A] = t
                else: (obj if suf == 2 else ent_)(A); assert '!' not in str(r[A])
            elif 0x74 <= o <= 0x78:
                c, nom, ar, re = met(w[pc+1]); arr = [y for t in ([] if o == 0x77 else [c]) + ar for y in ((t, t.lower()) if t in ('J', 'D') else (t,))]; assert len(arr) == A <= sale; b0 = w[pc+2]
                for k, t in enumerate(arr):
                    if t in ('J', 'D', 'j', 'd'): assert r[b0 + k] == t, (quien, pc, nom, k); continue
                    (obj if OBJ(t) else ent_)(b0 + k); val = r[b0 + k]
                    if '!' in val: assert k == 0 and nom == '<init>', (quien, pc, nom)
                if nom == '<init>': y = r[b0]; assert '!' in y; r = [y.split('L', 1)[0] and 'L' + y.split('L', 1)[1] if a == y else a for a in r]
                nuevo = ('ret', re) if re != 'V' else None
                if '-v' in sys.argv and quien not in revisar.__dict__.setdefault('v', set()): pass
            elif o in (0x0a, 0x0c): assert res and res[0] == 'ret' and OBJ(res[1]) == (o == 0x0c) and res[1] not in ('J', 'D'), (quien, pc); r[A] = res[1]
            elif o == 0x0b: assert res and res[0] == 'ret' and res[1] in ('J', 'D'), (quien, pc); r[A:A+2] = [res[1], res[1].lower()]
            elif o == 0x0d: assert res and res[0] == 'exc'; r[A] = res[1] if res[1] != '*' else 'Ljava/lang/Throwable;'
            res = nuevo; pc = sig
    return n, len(ini - set(vis))
tot = 0
for k in range(nc):
    c, ac, su, _, _, _, cl, _ = U('<8I', x, co + 32*k); a, p = ul(cl); b_, p = ul(p); dm, p = ul(p); vm, p = ul(p)
    for q_ in (a, b_):
        i = 0
        for _ in range(q_): dl, p = ul(p); i += dl; _, p = ul(p); assert cam(i)[0] == ty(c)
    for g in (dm, vm):
        i = 0
        for _ in range(g):
            dl, p = ul(p); i += dl; ac_, p = ul(p); of, p = ul(p); m = met(i); assert m[0] == ty(c) and of % 4 == 0
            yo = [] if ac_ & 8 else ['!t' + m[0] if m[1] == '<init>' else m[0]]; n, muertas = revisar(f'{m[0]}{m[1]}', ac_ & 8, of, yo + m[2], m[3]); tot += 1
            if '-v' in sys.argv: print('   ', ty(c)[1:-1].split('/')[-1], m[1], n, 'palabras', f'({muertas} sin usar)' if muertas else '')
print(f'código: bien, {nc} clases y {tot} métodos')
# --- seguridad: si alguien debilita algo por accidente, esto se detiene
p, nodos = 8, []
while p < len(b):
    ty_, hs, sz = U('<HHI', b, p)
    if ty_ == 0x102: nodos.append((S[U('<I', b, p+20)[0]], {S[a[1]]: S[a[6]] if a[5] == 3 else a[6] for a in (U('<IIIHBBI', b, p+36+20*k) for k in range(U('<H', b, p+28)[0]))}))
    p += sz
por = lambda n: [a for t_, a in nodos if t_ == n]; app = por('application')[0]; web = {n[len('assets/www/'):]: z.read(n) for n in z.namelist() if n.startswith('assets/www/')}; todo = b''.join(z.read(n) for n in z.namelist())
reglas = {
    'solo pide ubicación, sin internet': {a['name'] for a in por('uses-permission')} == {'android.permission.ACCESS_COARSE_LOCATION', 'android.permission.ACCESS_FINE_LOCATION'},
    'no se puede depurar': not app.get('debuggable') and not app.get('testOnly'),
    'sin copias de los datos': app.get('allowBackup') == 0 and 'dataExtractionRules' in app,
    'sin conexiones sin cifrar': app.get('usesCleartextTraffic') == 0,
    'sin estadísticas del WebView': {'name': 'android.webkit.WebView.MetricsOptOut', 'value': 0xffffffff} in por('meta-data'),
    'una sola pantalla y nada más expuesto': len(por('activity')) == 1 and por('activity')[0].get('taskAffinity') == '' and not any(por(t_) for t_ in ('service', 'receiver', 'provider', 'activity-alias')),
    'solo los archivos esperados': set(web) == {'index.html', 'app.js', 'app.css', 'cierres.json', 'dia.webp', 'noche.webp'},
    'página sin código en línea': b'<script>' not in web['index.html'] and b'style=' not in web['index.html'] and b' on' + b'load=' not in web['index.html'],
    'sin eval': b'eval(' not in web['app.js'] and b'new Function' not in web['app.js'],
    'política de contenido presente': b"default-src 'none'" in x and b"require-trusted-types-for 'script'" in x,
    'sin llaves ni contraseñas dentro': not any(m in todo for m in (b'PRIVATE KEY', b'.p12', b'clave.txt')),
    'llave de 2048 bits o más': cert.public_key().key_size >= 2048,
}
for r_, si in reglas.items(): print(('  bien  ' if si else '  FALLA ') + r_)
print('huella del certificado:', cert.fingerprint(hashes.SHA256()).hex()); print('huella del APK:', hashlib.sha256(d).hexdigest()); sys.exit(not all(reglas.values()))
