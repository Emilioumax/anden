"""Construye Anden.ipa sin Mac ni Xcode, para probar en un iPhone propio. Necesita clang y ld64.lld (LLVM 15 o más) y Pillow.
Uso: python ios/construir_ipa.py listo-para-publicar Anden.ipa
Sale sin firma de Apple: para instalarlo hay que firmarlo con un Apple ID (por ejemplo, con Sideloadly).
No sirve para la App Store: para eso está el proyecto de Xcode (crear_proyecto.py)."""
import io, plistlib, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path
from PIL import Image
from comun import AQUI, CODIGO, INFO, MIN, PAQUETE, PRIVACIDAD, VERSION, web
WEB, SALIDA, SDK, APP = Path(sys.argv[1]), Path(sys.argv[2]), '18.0', 'Payload/Anden.app/'
def busca(*nombres):
    for n in nombres:
        if shutil.which(n): return n
    sys.exit(f'Falta {nombres[0]}. Instala clang y lld (LLVM).')

def ejecutable():
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([busca('clang', 'clang-18'), '-target', f'arm64-apple-ios{MIN}', f'-fobjc-runtime=ios-{MIN}', '-fblocks', '-Os', '-Wall', '-Werror',
                        '-c', AQUI / 'principal.m', '-o', f'{d}/p.o'], check=True)
        subprocess.run([busca('ld64.lld', 'ld64.lld-18'), '-arch', 'arm64', '-platform_version', 'ios', MIN, SDK, '-syslibroot', AQUI / 'sdk', '-o', f'{d}/Anden', f'{d}/p.o',
                        '-lSystem', '-lobjc', *[x for f in ('UIKit', 'Foundation', 'CoreFoundation', 'WebKit', 'CoreLocation') for x in ('-needed_framework', f)],
                        '-dead_strip', '-adhoc_codesign'], check=True)
        return Path(f'{d}/Anden').read_bytes()

ICONOS = {'Icono60@2x.png': 120, 'Icono60@3x.png': 180, 'Icono76@2x~ipad.png': 152, 'Icono83.5@2x~ipad.png': 167}
def icono(lado):
    i = Image.open(AQUI / 'icono.png').convert('RGB').resize((lado, lado), Image.LANCZOS); b = io.BytesIO(); i.save(b, 'PNG'); return b.getvalue()

info = {**INFO, 'CFBundleIdentifier': PAQUETE, 'CFBundleExecutable': 'Anden', 'CFBundleShortVersionString': VERSION, 'CFBundleVersion': CODIGO, 'CFBundleSupportedPlatforms': ['iPhoneOS'],
    'DTPlatformName': 'iphoneos', 'DTPlatformVersion': SDK, 'DTSDKName': f'iphoneos{SDK}', 'MinimumOSVersion': MIN, 'UIDeviceFamily': [1, 2], 'UILaunchScreen': {},
    'CFBundleIcons': {'CFBundlePrimaryIcon': {'CFBundleIconFiles': ['Icono60'], 'UIPrerenderedIcon': False}},
    'CFBundleIcons~ipad': {'CFBundlePrimaryIcon': {'CFBundleIconFiles': ['Icono60', 'Icono76', 'Icono83.5'], 'UIPrerenderedIcon': False}}}
archivos = {'Anden': ejecutable(), 'Info.plist': plistlib.dumps(info, fmt=plistlib.FMT_BINARY), 'PkgInfo': b'APPL????', 'PrivacyInfo.xcprivacy': plistlib.dumps(PRIVACIDAD),
            **{f'www/{n}': d for n, d in web(WEB).items()}, **{n: icono(l) for n, l in ICONOS.items()}}
with zipfile.ZipFile(SALIDA, 'w', zipfile.ZIP_DEFLATED) as z:
    for n, d in archivos.items():
        e = zipfile.ZipInfo(APP + n, (2026, 1, 1, 0, 0, 0)); e.compress_type = zipfile.ZIP_DEFLATED; e.create_system = 3
        e.external_attr = (0o100755 if n == 'Anden' else 0o100644) << 16; z.writestr(e, d)
print(f'IPA {VERSION} (código {CODIGO}) {SALIDA.stat().st_size} bytes, sin firma de Apple')
