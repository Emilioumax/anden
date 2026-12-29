"""Relee un AAB desde cero: firma, estructura, manifiesto, recursos y lo que pide Google Play. Uso: python android/revisar_aab.py Anden.aab [-v]
La comprobación definitiva es la de Google (bundletool validate), que corre en .github/workflows/tiendas.yml."""
import subprocess, sys, zipfile
z = zipfile.ZipFile(sys.argv[1]); nombres = [n for n in z.namelist() if not n.startswith('META-INF/')]; fallas = []
def ok(q, si, x=''): print(('  bien  ' if si else '  FALLA ') + q, '' if si else x); si or fallas.append(q)
def leer(b):
    """Protocol Buffers sin esquema: {campo: [valores]}."""
    p, o = 0, {}
    def v():
        nonlocal p; r = s = 0
        while True:
            c = b[p]; p += 1; r |= (c & 127) << s; s += 7
            if c < 128: return r
    while p < len(b):
        k = v(); t = k & 7
        if t == 0: x = v()
        elif t == 2: n = v(); assert p + n <= len(b); x = b[p:p+n]; p += n
        else: raise ValueError(f'tipo {t}')
        o.setdefault(k >> 3, []).append(x)
    return o
uno = lambda m, c, d=b'': m.get(c, [d])[0]; txt = lambda m, c: uno(m, c).decode()
r = subprocess.run(['jarsigner', '-verify', '-strict', sys.argv[1]], capture_output=True, text=True); ok('firma', 'jar verified' in r.stdout, r.stdout[-200:])
ok('estructura', set(nombres) == {'BundleConfig.pb', 'base/manifest/AndroidManifest.xml', 'base/resources.pb', 'base/dex/classes.dex', 'base/res/mipmap-xxxhdpi-v4/icono.png', 'base/res/mipmap-xxxhdpi-v4/icono_frente.png', 'base/res/mipmap-anydpi-v26/icono.xml', 'base/res/xml/reglas.xml', *(f'base/assets/www/{n}' for n in ('index.html', 'app.js', 'app.css', 'cierres.json', 'dia.webp', 'noche.webp'))}, nombres)
# recursos: identificadores, archivos y referencias
tabla, ids, rutas, refs = leer(z.read('base/resources.pb')), {}, {}, set(); paq = leer(uno(tabla, 2)); ok('paquete', txt(paq, 2) == 'mx.anden.app' and uno(leer(uno(paq, 1)), 1, 0) == 0x7f)
for t in map(leer, paq[3]):
    for e in map(leer, t[3]):
        i = 0x7f000000 | uno(leer(uno(t, 1)), 1, 0) << 16 | uno(leer(uno(e, 1)), 1, 0); ids[i] = f'{txt(t, 2)}/{txt(e, 2)}'
        for cv in map(leer, e[6]):
            val = leer(uno(cv, 2)); item = leer(uno(val, 4)) if 4 in val else {}
            if 5 in item: a = leer(item[5][0]); rutas[txt(a, 1)] = uno(a, 2, 0)
            if 5 in val:
                for en in leer(uno(leer(val[5][0]), 2)).get(3, []):
                    it = leer(uno(leer(en), 4))
                    if 1 in it: refs.add(uno(leer(it[1][0]), 2, 0))
ok('cada archivo de recursos existe', {f'base/{x}' for x in rutas} == {n for n in nombres if n.startswith('base/res/')}, rutas); ok('formato de cada archivo', all(v == (1 if k.endswith('.png') else 3) for k, v in rutas.items()))
nodos = []
def arbol(b, d=0):
    e = leer(uno(leer(b), 1)); at = {}
    for a in map(leer, e.get(4, [])):
        at[txt(a, 2)] = txt(a, 3)
        if 6 in a and 1 in (it := leer(a[6][0])): i = uno(leer(it[1][0]), 2, 0); refs.add(i); assert txt(a, 3) == '@' + ids.get(i, '?'), (a, i)
        assert (5 in a) == (1 in a), txt(a, 2)
    nodos.append((txt(e, 3), at)); '-v' in sys.argv and print('  ' * d + nodos[-1][0], at)
    for h in e.get(5, []): arbol(h, d + 1)
for n in ('base/res/mipmap-anydpi-v26/icono.xml', 'base/res/xml/reglas.xml', 'base/manifest/AndroidManifest.xml'): nodos.clear(); arbol(z.read(n))
ok('toda referencia apunta a un recurso', refs <= set(ids), refs - set(ids))
por = lambda n: [a for t, a in nodos if t == n]; m, app, act = por('manifest')[0], por('application')[0], por('activity')[0]
ok('versión', m['package'] == 'mx.anden.app' and int(m['versionCode']) > 0 and m['versionName'].count('.') == 2, m); ok('apunta a Android 16 (API 36)', int(por('uses-sdk')[0]['targetSdkVersion']) >= 36)
ok('solo pide ubicación aproximada, sin internet', [a['name'] for a in por('uses-permission')] == ['android.permission.ACCESS_COARSE_LOCATION'], por('uses-permission'))
ok('no se puede depurar y no copia datos', 'debuggable' not in app and app['allowBackup'] == 'false' and app['usesCleartextTraffic'] == 'false'); ok('gesto de atrás nuevo', app['enableOnBackInvokedCallback'] == 'true')
ok('pantalla de entrada', act['exported'] == 'true' and {'android.intent.action.MAIN'} == {a['name'] for a in por('action')} and not any(por(x) for x in ('service', 'receiver', 'provider')))
ok('sin librerías nativas (nada que ajustar para páginas de 16 KB)', not any('/lib/' in n for n in nombres)); ok('sin la llave ni su contraseña', not any(b in z.read(n) for n in nombres for b in (b'PRIVATE KEY', b'.p12', b'clave.txt')))
sys.exit(bool(fallas))
