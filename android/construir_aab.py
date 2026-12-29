"""Construye Anden.aab, el formato que pide Google Play, sin el SDK de Android. Usa lo mismo que construir_apk.py, además de jarsigner (viene con el JDK).
Uso: python android/construir_aab.py carpeta_web salida.aab
Solo pide la ubicación aproximada: Google no acepta la precisa para buscar lugares cercanos (ver tienda/google-play)."""
import os, struct, subprocess, sys, zipfile
from pathlib import Path
import construir_apk as c

# --- Protocol Buffers: solo lo necesario para escribirlos. Los números de campo son los de Resources.proto y Configuration.proto de Android
def var(n): return bytes([n]) if n < 128 else bytes([n & 127 | 128]) + var(n >> 7)
def ent(campo, n): return var(campo << 3) + var(n & 0xffffffffffffffff)
def msj(campo, b): b = b.encode() if isinstance(b, str) else b; return var(campo << 3 | 2) + var(len(b)) + b

NOMBRES = {c.ICONO: 'mipmap/icono', c.FRENTE: 'mipmap/icono_frente', c.AZUL: 'color/azul', c.TEMA: 'style/Tema', c.REGLAS: 'xml/reglas'}
ESTILO = {0x01010054: 'windowBackground', 0x01010056: 'windowNoTitle', 0x010102cd: 'windowActionBar', 0x01010451: 'statusBarColor', 0x01010452: 'navigationBarColor', 0x0101062c: 'windowSplashScreenBackground'}
def valor(t, d):
    """(texto, Item) de un valor del árbol compartido con el APK."""
    if t == 1: return '@' + NOMBRES[d], msj(1, ent(2, d) + msj(3, NOMBRES[d]))
    texto, prim = {0x10: (str(d), ent(6, d)), 0x11: (hex(d), ent(7, d)), 0x12: ('true' if d else 'false', ent(8, 1 if d else 0)), 0x1c: (f'#{d:08x}', ent(9, d))}[t]
    return texto, msj(7, prim)
def nodo(n, raiz=False):
    e = msj(1, msj(1, 'android') + msj(2, c.NS)) if raiz else b''
    e += msj(3, n[0])
    for a, v in sorted(n[1].items(), key=lambda x: c.ATR.get(x[0], 1 << 40)):
        propio = a[0] != '!'; texto, item = (v, None) if isinstance(v, str) else valor(*v)
        e += msj(4, (msj(1, c.NS) if propio else b'') + msj(2, a if propio else a[1:]) + msj(3, texto) + (ent(5, c.ATR[a]) if propio else b'') + (msj(6, item) if item else b''))
    return msj(1, e + b''.join(msj(5, nodo(h)) for h in n[2]))

ARCHIVOS = {'res/mipmap-xxxhdpi-v4/icono.png': 'icono.png', 'res/mipmap-xxxhdpi-v4/icono_frente.png': 'icono_frente.png'}
def recursos():
    conf = lambda densidad=0, sdk=0: msj(1, (ent(18, densidad) if densidad else b'') + (ent(24, sdk) if sdk else b''))
    con = lambda conf_, val: msj(6, conf_ + msj(2, val))
    archivo = lambda ruta, tipo: msj(4, msj(5, msj(1, ruta) + ent(2, tipo)))   # 1 PNG, 3 XML en protobuf
    entrada = lambda i, nombre, *valores: msj(3, msj(1, ent(1, i) if i else b'') + msj(2, nombre) + b''.join(valores))
    tipo = lambda i, nombre, *entradas: msj(3, msj(1, ent(1, i)) + msj(2, nombre) + b''.join(entradas))
    estilo = msj(5, msj(2, msj(1, ent(2, 0x01030237) + msj(3, 'android:style/Theme.Material.Light')) + b''.join(msj(3, msj(3, ent(1, 1) + ent(2, k) + msj(3, f'android:attr/{ESTILO[k]}')) + msj(4, valor(*v)[1])) for k, v in sorted(c.ESTILO.items()))))
    return msj(2, msj(1, ent(1, 0x7f)) + msj(2, c.PAQUETE)
        + tipo(1, 'mipmap', entrada(0, 'icono', con(conf(640, 4), archivo('res/mipmap-xxxhdpi-v4/icono.png', 1)), con(conf(0xfffe, 26), archivo('res/mipmap-anydpi-v26/icono.xml', 3))), entrada(1, 'icono_frente', con(conf(640, 4), archivo('res/mipmap-xxxhdpi-v4/icono_frente.png', 1))))
        + tipo(2, 'color', entrada(0, 'azul', con(conf(), msj(4, msj(7, ent(9, 0xff2b3ff2))))))
        + tipo(3, 'style', entrada(0, 'Tema', con(conf(), estilo)))
        + tipo(4, 'xml', entrada(0, 'reglas', con(conf(), archivo('res/xml/reglas.xml', 3)))))

def firmar(f):
    """Firma JAR con la misma llave del APK. En Play será la llave de carga."""
    d = c.AQUI / 'firma'; c.firma()   # crea la llave si no existe y comprueba la contraseña
    clave = os.environ.get('ANDEN_CLAVE') or (d / 'clave.txt').read_text().strip()
    r = subprocess.run(['jarsigner', '-keystore', d / 'anden.p12', '-storetype', 'PKCS12', '-storepass:env', 'ANDEN_CLAVE', '-sigalg', 'SHA256withRSA', '-digestalg', 'SHA-256', f, 'anden'], env={**os.environ, 'ANDEN_CLAVE': clave}, capture_output=True, text=True)
    if r.returncode: sys.exit('No se pudo firmar: ' + r.stdout[-400:])

if __name__ == '__main__':
    web, salida = Path(sys.argv[1]), Path(sys.argv[2])
    archivos = {'BundleConfig.pb': msj(1, msj(2, '1.18.1')), 'base/manifest/AndroidManifest.xml': nodo(c.manifiesto(precisa=False), True), 'base/resources.pb': recursos(), 'base/dex/classes.dex': c.compilar(),
        **{f'base/{r}': (c.AQUI / 'res' / n).read_bytes() for r, n in ARCHIVOS.items()},
        'base/res/mipmap-anydpi-v26/icono.xml': nodo(c.icono_adaptable(), True), 'base/res/xml/reglas.xml': nodo(c.reglas(), True),
        'base/assets/www/index.html': c.pagina(web), **{f'base/assets/www/{n}': (web / n).read_bytes() for n in ('app.js', 'app.css', 'cierres.json', 'dia.webp', 'noche.webp')}}
    with zipfile.ZipFile(salida, 'w', zipfile.ZIP_DEFLATED) as z:
        for n, d in archivos.items(): e = zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)); e.compress_type = zipfile.ZIP_DEFLATED; z.writestr(e, d)
    firmar(salida); print('AAB', c.VERSION, f'(código {c.CODIGO}, Android {c.META})', salida.stat().st_size, 'bytes')
