"""Construye Anden.apk sin el SDK de Android. Necesita Java (JDK 17 o más), Python 3 y el paquete cryptography.
Uso: python android/construir_apk.py carpeta_web salida.apk
La carpeta web es la app compilada (listo-para-publicar). La firma vive en android/firma: guárdala, porque
sin ella no se pueden instalar actualizaciones encima de la app."""
import datetime, getpass, hashlib, json, os, re, secrets, struct, subprocess, sys, tempfile, zlib
from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization as ser
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.serialization import pkcs12
AQUI = Path(__file__).resolve().parent; sys.path.insert(0, str(AQUI))
import api, dex
PAQUETE, MIN, META = 'mx.anden.app', 24, 36
VERSION = json.loads((AQUI.parent / 'package.json').read_text(encoding='utf-8'))['version']
CODIGO = sum(int(x) * m for x, m in zip(VERSION.split('.'), (10000, 100, 1)))
ATR = dict(theme=0x01010000, label=0x01010001, icon=0x01010002, name=0x01010003, exported=0x01010010, launchMode=0x0101001d, configChanges=0x0101001f,
           drawable=0x01010199, minSdkVersion=0x0101020c, versionCode=0x0101021b, versionName=0x0101021c, windowSoftInputMode=0x0101022b,
           taskAffinity=0x01010012, value=0x01010024, usesCleartextTraffic=0x010104ec, dataExtractionRules=0x0101063e, enableOnBackInvokedCallback=0x0101066c, targetSdkVersion=0x01010270, allowBackup=0x01010280, required=0x0101028e, supportsRtl=0x010103af)
ICONO, FRENTE, AZUL, TEMA, REGLAS = 0x7f010000, 0x7f010001, 0x7f020000, 0x7f030000, 0x7f040000
NS = 'http://schemas.android.com/apk/res/android'
ref, ent, hexa, logico, color = (lambda t: lambda v: (t, v & 0xffffffff))(1), (lambda v: (0x10, v)), (lambda v: (0x11, v)), (lambda v: (0x12, 0xffffffff if v else 0)), (lambda v: (0x1c, v))

def cadenas(xs):
    datos, offs = b'', []
    for x in xs: offs.append(len(datos)); u = x.encode('utf-16-le'); datos += struct.pack('<H', len(u) // 2) + u + b'\0\0'
    datos += b'\0' * (-len(datos) % 4); ini = 28 + 4 * len(xs)
    return struct.pack('<HHIIIIII', 1, 28, ini + len(datos), len(xs), 0, 0, ini, 0) + struct.pack(f'<{len(xs)}I', *offs) + datos

def xml(arbol):
    """arbol = (etiqueta, {atributo: valor}, [hijos]); los atributos sin prefijo android llevan '!'."""
    usados, otras = set(), ['android', NS]
    def ver(n):
        otras.append(n[0])
        for a, v in n[1].items():
            otras.append(a[1:]) if a[0] == '!' else usados.add(a)
            if isinstance(v, str): otras.append(v)
        for h in n[2]: ver(h)
    ver(arbol); usados = sorted(usados, key=ATR.get); S = usados + list(dict.fromkeys(otras)); fin = {s: i for i, s in reversed(list(enumerate(S)))}
    libre = {s: len(usados) + i for i, s in enumerate(S[len(usados):])}; out = b''
    nodo = lambda t, cuerpo: struct.pack('<HHIII', t, 16, 16 + len(cuerpo), 1, 0xffffffff) + cuerpo
    def pon(n):
        nonlocal out; at = b''
        for a, v in sorted(n[1].items(), key=lambda x: ATR.get(x[0], 1 << 40)):
            t, d = (3, libre[v]) if isinstance(v, str) else v
            at += struct.pack('<IIIHBBI', 0xffffffff if a[0] == '!' else libre[NS], libre[a[1:]] if a[0] == '!' else usados.index(a), d if t == 3 else 0xffffffff, 8, 0, t, d)
        out += nodo(0x102, struct.pack('<IIHHHHHH', 0xffffffff, libre[n[0]], 20, 20, len(n[1]), 0, 0, 0) + at)
        for h in n[2]: pon(h)
        out += nodo(0x103, struct.pack('<II', 0xffffffff, libre[n[0]]))
    esp = struct.pack('<II', libre['android'], libre[NS]); pon(arbol)
    cuerpo = cadenas(S) + struct.pack('<HHI', 0x180, 8, 8 + 4 * len(usados)) + struct.pack(f'<{len(usados)}I', *(ATR[a] for a in usados)) + nodo(0x100, esp) + out + nodo(0x101, esp)
    return struct.pack('<HHI', 3, 8, 8 + len(cuerpo)) + cuerpo

# windowBackground, windowNoTitle, windowActionBar, statusBarColor, navigationBarColor y windowSplashScreenBackground.
# El fondo debe ser un recurso con nombre: el arranque de Android 12+ no acepta colores sueltos
ESTILO = {0x01010054: ref(AZUL), 0x01010056: logico(1), 0x010102cd: logico(0), 0x01010451: color(0xff2b3ff2), 0x01010452: color(0xff2b3ff2), 0x0101062c: ref(AZUL)}
def config(densidad=0, sdk=0): return struct.pack('<IIIBBHIIHHI', 64, 0, 0, 0, 0, densidad, 0, 0, sdk, 0, 0).ljust(64, b'\0')
def recursos():
    textos = ['res/mipmap-xxxhdpi-v4/icono.png', 'res/mipmap-xxxhdpi-v4/icono_frente.png', 'res/mipmap-anydpi-v26/icono.xml', 'res/xml/reglas.xml']; claves = ['icono', 'icono_frente', 'azul', 'Tema', 'reglas']
    simple = lambda k, t, d: struct.pack('<HHIHBBI', 8, 0, k, 8, 0, t, d)
    def bolsa(k, padre, items): return struct.pack('<HHIII', 16, 1, k, padre, len(items)) + b''.join(struct.pack('<IHBBI', a, 8, 0, t, d) for a, (t, d) in sorted(items.items()))
    def tipo(i, conf, entradas):
        offs, datos = [], b''
        for e in entradas: offs.append(0xffffffff if e is None else len(datos)); datos += e or b''
        ini = 84 + 4 * len(offs); return struct.pack('<HHIBBHII', 0x201, 84, ini + len(datos), i, 0, 0, len(offs), ini) + conf + struct.pack(f'<{len(offs)}I', *offs) + datos
    spec = lambda i, banderas: struct.pack('<HHIBBHI', 0x202, 16, 16 + 4 * len(banderas), i, 0, 0, len(banderas)) + struct.pack(f'<{len(banderas)}I', *banderas)
    cuerpo = spec(1, [0x500, 0x100]) + tipo(1, config(640, 4), [simple(0, 3, 0), simple(1, 3, 1)]) + tipo(1, config(0xfffe, 26), [simple(0, 3, 2), None])
    cuerpo += spec(2, [0]) + tipo(2, config(), [simple(2, 0x1c, 0xff2b3ff2)]) + spec(3, [0]) + tipo(3, config(), [bolsa(3, 0x01030237, ESTILO)]) + spec(4, [0]) + tipo(4, config(), [simple(4, 3, 3)])   # hereda de Theme.Material.Light
    tn, kn = cadenas(['mipmap', 'color', 'style', 'xml']), cadenas(claves)
    paq = struct.pack('<HHII', 0x200, 288, 288 + len(tn) + len(kn) + len(cuerpo), 0x7f) + PAQUETE.encode('utf-16-le').ljust(256, b'\0') + struct.pack('<IIIII', 288, 4, 288 + len(tn), len(claves), 0) + tn + kn + cuerpo
    g = cadenas(textos); return struct.pack('<HHII', 2, 12, 12 + len(g) + len(paq), 1) + g + paq

def manifiesto(precisa=True):
    """Con precisa=False (Google Play) solo pide la ubicación aproximada: su política no acepta la precisa para buscar lugares cercanos."""
    permiso = lambda p: ('uses-permission', {'name': f'android.permission.{p}'}, [])
    return ('manifest', {'!package': PAQUETE, 'versionCode': ent(CODIGO), 'versionName': VERSION}, [
        ('uses-sdk', {'minSdkVersion': ent(MIN), 'targetSdkVersion': ent(META)}, []),
        # Sin permiso de internet a propósito: la app no puede enviar nada a ningún lado
        permiso('ACCESS_COARSE_LOCATION'), *([permiso('ACCESS_FINE_LOCATION')] if precisa else []),
        *[('uses-feature', {'name': f'android.hardware.location{x}', 'required': logico(0)}, []) for x in ('', '.gps', '.network')],
        ('application', {'label': 'Andén', 'icon': ref(ICONO), 'theme': ref(TEMA), 'allowBackup': logico(0), 'dataExtractionRules': ref(REGLAS), 'usesCleartextTraffic': logico(0), 'taskAffinity': '', 'supportsRtl': logico(1), 'enableOnBackInvokedCallback': logico(1)}, [
            ('meta-data', {'name': 'android.webkit.WebView.MetricsOptOut', 'value': logico(1)}, []),   # sin estadísticas de uso para Google
            ('activity', {'name': f'{PAQUETE}.Principal', 'label': 'Andén', 'exported': logico(1), 'launchMode': ent(2), 'taskAffinity': '', 'configChanges': hexa(0xdf0), 'windowSoftInputMode': hexa(0x10)}, [
                ('intent-filter', {}, [('action', {'name': 'android.intent.action.MAIN'}, []), ('category', {'name': 'android.intent.category.LAUNCHER'}, [])])])])])

def reglas():
    """Android 12+: ni copia en la nube ni traspaso a otro celular."""
    fuera = lambda: [('exclude', {'!domain': d, '!path': '.'}, []) for d in ('root', 'file', 'database', 'sharedpref', 'external')]
    return ('data-extraction-rules', {}, [('cloud-backup', {}, fuera()), ('device-transfer', {}, fuera())])
def icono_adaptable(): return ('adaptive-icon', {}, [('background', {'drawable': ref(AZUL)}, []), ('foreground', {'drawable': ref(FRENTE)}, [])])

def compilar():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); subprocess.run(['javac', '--release', '8', '-Xlint:-options', '-g:none', '-encoding', 'UTF-8', '-d', str(t / 'sal'), *api.escribir(t / 'api'), *map(str, sorted((AQUI / 'java').rglob('*.java')))], check=True, stderr=subprocess.PIPE)
        return dex.crear([f.read_bytes() for f in sorted((t / 'sal' / PAQUETE.replace('.', '/')).glob('*.class'))])

def zip_(archivos):
    cuerpo, central = b'', b''
    for nombre, datos, guardar in archivos:
        c = zlib.compressobj(9, zlib.DEFLATED, -15); z = datos if guardar else c.compress(datos) + c.flush(); n = nombre.encode(); met = 0 if guardar else 8
        extra = b'\0' * (-(len(cuerpo) + 30 + len(n)) % 4) if guardar else b''; comun = struct.pack('<HHHHHIIIH', 20, 0x800, met, 0, 0x21 | 1 << 5, zlib.crc32(datos), len(z), len(datos), len(n))
        central += struct.pack('<IH', 0x02014b50, 20) + comun + struct.pack('<HHHHII', 0, 0, 0, 0, 0, len(cuerpo)) + n
        cuerpo += struct.pack('<I', 0x04034b50) + comun + struct.pack('<H', len(extra)) + n + extra + z
    return cuerpo, central, len(archivos)

def privado(ruta, datos):
    """Archivo que solo puede leer quien lo creó."""
    with open(os.open(ruta, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'wb') as h: h.write(datos)

def firma():
    d = AQUI / 'firma'; f, c = d / 'anden.p12', d / 'clave.txt'
    if not f.exists():
        d.mkdir(exist_ok=True); clave = secrets.token_urlsafe(18); k = rsa.generate_private_key(65537, 2048); n = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, 'Anden')]); hoy = datetime.datetime.now(datetime.timezone.utc)
        cert = x509.CertificateBuilder().subject_name(n).issuer_name(n).public_key(k.public_key()).serial_number(x509.random_serial_number()).not_valid_before(hoy - datetime.timedelta(1)).not_valid_after(hoy + datetime.timedelta(365 * 30)).sign(k, hashes.SHA256())
        privado(f, pkcs12.serialize_key_and_certificates(b'anden', k, cert, None, ser.BestAvailableEncryption(clave.encode()))); privado(c, clave.encode())
    # La contraseña puede vivir fuera de esta carpeta: variable ANDEN_CLAVE, clave.txt o escrita al momento
    clave = os.environ.get('ANDEN_CLAVE') or (c.read_text() if c.exists() else getpass.getpass('Contraseña de la firma: '))
    k, cert, _ = pkcs12.load_key_and_certificates(f.read_bytes(), clave.strip().encode()); return k, cert

def firmar(cuerpo, central, n):
    k, cert = firma(); p = lambda b: struct.pack('<I', len(b)) + b
    fin = lambda off: struct.pack('<IHHHHIIH', 0x06054b50, 0, 0, n, n, len(central), off, 0)
    trozos = [s[i:i + (1 << 20)] for s in (cuerpo, central, fin(len(cuerpo))) for i in range(0, len(s), 1 << 20)]
    h = hashlib.sha256(b'\x5a' + struct.pack('<I', len(trozos)) + b''.join(hashlib.sha256(b'\xa5' + struct.pack('<I', len(t)) + t).digest() for t in trozos)).digest()
    alg = struct.pack('<I', 0x0103); datos = p(p(alg + p(h))) + p(p(cert.public_bytes(ser.Encoding.DER))) + p(b'')
    f = k.sign(datos, padding.PKCS1v15(), hashes.SHA256()); pub = k.public_key().public_bytes(ser.Encoding.DER, ser.PublicFormat.SubjectPublicKeyInfo)
    v2 = p(p(p(datos) + p(p(alg + p(f))) + p(pub))); par = struct.pack('<QI', len(v2) + 4, 0x7109871a) + v2; t = struct.pack('<Q', len(par) + 24)
    bloque = t + par + t + b'APK Sig Block 42'; return cuerpo + bloque + central + fin(len(cuerpo) + len(bloque))

def pagina(web):
    html = (web / 'index.html').read_text(encoding='utf-8')
    html = re.sub(r'\n\s*<link rel="(?:manifest|icon|apple-touch-icon)"[^>]*>', '', html)
    html = re.sub(r'\n\s*<meta http-equiv="Content-Security-Policy"[^>]*>', '', html)   # en Android la política va en las cabeceras
    assert re.findall(r'<script[^>]*>', html) == ['<script src="./app.js">'] and 'style=' not in html, 'la página no debe llevar código ni estilos en línea'
    return html.encode()

if __name__ == '__main__':
    web, salida = Path(sys.argv[1]), Path(sys.argv[2])
    res = AQUI / 'res'; archivos = [('AndroidManifest.xml', xml(manifiesto()), False), ('classes.dex', compilar(), False), ('resources.arsc', recursos(), True),
        ('res/mipmap-xxxhdpi-v4/icono.png', (res / 'icono.png').read_bytes(), True), ('res/mipmap-xxxhdpi-v4/icono_frente.png', (res / 'icono_frente.png').read_bytes(), True), ('res/mipmap-anydpi-v26/icono.xml', xml(icono_adaptable()), False), ('res/xml/reglas.xml', xml(reglas()), False),
        ('assets/www/index.html', pagina(web), False)] + [(f'assets/www/{n}', (web / n).read_bytes(), False) for n in ('app.js', 'app.css', 'cierres.json', 'dia.webp', 'noche.webp')]
    salida.write_bytes(firmar(*zip_(archivos))); print('APK', VERSION, f'(código {CODIGO})', salida.stat().st_size, 'bytes')
