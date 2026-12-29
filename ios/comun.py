"""Lo que comparten el IPA sin Xcode (construir_ipa.py) y el proyecto de Xcode (crear_proyecto.py)."""
import json, re
from pathlib import Path
AQUI = Path(__file__).resolve().parent
VERSION = json.loads((AQUI.parent / 'package.json').read_text(encoding='utf-8'))['version']
CODIGO = str(sum(int(n) * m for n, m in zip(VERSION.split('.'), (10000, 100, 1))))
PAQUETE, MIN = 'mx.anden.app', '15.4'  # 15.4: la primera versión de iOS con <dialog>
CSP = "default-src 'none'; script-src 'self' anden:; style-src 'self' anden:; font-src data:; img-src 'self' anden: data:; connect-src 'self' anden:; base-uri 'none'; form-action 'none'"
AZUL = (43, 63, 242)

def web(carpeta):
    """Los cuatro archivos de la app, con la política de contenido que corresponde a iPhone."""
    s = (carpeta / 'index.html').read_text(encoding='utf-8')
    s = re.sub(r'\s*<link rel="(?:manifest|icon|apple-touch-icon)"[^>]*>', '', s)
    s, n = re.subn(r'(<meta http-equiv="Content-Security-Policy" content=")[^"]*', lambda m: m[1] + CSP, s)
    assert n == 1 and not re.search(r'<script(?![^>]*src=)|<style|style=', s), 'la página trae código en línea o le falta la política'
    return {'index.html': s.encode(), **{n: (carpeta / n).read_bytes() for n in ('app.js', 'app.css', 'cierres.json', 'dia.webp', 'noche.webp')}}

_orientacion = lambda *xs: [f'UIInterfaceOrientation{x}' for x in xs]
INFO = {
    'CFBundleName': 'Andén', 'CFBundleDisplayName': 'Andén', 'CFBundlePackageType': 'APPL', 'CFBundleInfoDictionaryVersion': '6.0', 'CFBundleDevelopmentRegion': 'es', 'CFBundleLocalizations': ['es'],
    'LSRequiresIPhoneOS': True, 'LSApplicationCategoryType': 'public.app-category.navigation', 'UIRequiredDeviceCapabilities': ['arm64'], 'UIViewControllerBasedStatusBarAppearance': True,
    'UISupportedInterfaceOrientations': _orientacion('Portrait', 'LandscapeLeft', 'LandscapeRight'), 'UISupportedInterfaceOrientations~ipad': _orientacion('Portrait', 'PortraitUpsideDown', 'LandscapeLeft', 'LandscapeRight'),
    'UIApplicationSceneManifest': {'UIApplicationSupportsMultipleScenes': False, 'UISceneConfigurations': {'UIWindowSceneSessionRoleApplication': [{'UISceneConfigurationName': 'Principal', 'UISceneDelegateClassName': 'Escena'}]}},
    'UIApplicationShortcutItems': [{'UIApplicationShortcutItemType': t, 'UIApplicationShortcutItemTitle': n, 'UIApplicationShortcutItemIconSymbolName': s} for t, n, s in (('rutas', 'Planear un viaje', 'tram.fill'), ('mapa', 'Ver el mapa', 'map.fill'), ('avisos', 'Avisos y cierres', 'exclamationmark.triangle.fill'))],
    'NSLocationWhenInUseUsageDescription': 'Andén usa tu ubicación para mostrarte las estaciones más cercanas. No la guarda ni la envía.',
    'ITSAppUsesNonExemptEncryption': False,
}
PRIVACIDAD = {'NSPrivacyTracking': False, 'NSPrivacyTrackingDomains': [], 'NSPrivacyCollectedDataTypes': [], 'NSPrivacyAccessedAPITypes': []}
