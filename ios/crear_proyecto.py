"""Genera el proyecto de Xcode para la App Store: ios/Anden.xcodeproj, Info.plist, Assets.xcassets, PrivacyInfo.xcprivacy y www.
Uso: python ios/crear_proyecto.py listo-para-publicar   (en cualquier computadora; compilarlo sí necesita Xcode)"""
import hashlib, json, plistlib, re, shutil, sys
from pathlib import Path
from comun import AQUI, AZUL, CODIGO, INFO, MIN, PAQUETE, PRIVACIDAD, VERSION, web
def escribe(ruta, d): p = AQUI / ruta; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(d if isinstance(d, bytes) else d.encode())
for n in ('www', 'Assets.xcassets'): shutil.rmtree(AQUI / n, ignore_errors=True)
for n, d in web(Path(sys.argv[1])).items(): escribe(f'www/{n}', d)
escribe('PrivacyInfo.xcprivacy', plistlib.dumps(PRIVACIDAD))
escribe('Info.plist', plistlib.dumps({**INFO, 'CFBundleIdentifier': '$(PRODUCT_BUNDLE_IDENTIFIER)', 'CFBundleExecutable': '$(EXECUTABLE_NAME)', 'CFBundleShortVersionString': '$(MARKETING_VERSION)', 'CFBundleVersion': '$(CURRENT_PROJECT_VERSION)', 'UILaunchScreen': {'UIColorName': 'Fondo'}}))
autor = {'info': {'author': 'xcode', 'version': 1}}; J = lambda x: json.dumps(x, indent=2)
escribe('Assets.xcassets/Contents.json', J(autor)); escribe('Assets.xcassets/AppIcon.appiconset/icono.png', (AQUI / 'icono.png').read_bytes())
escribe('Assets.xcassets/AppIcon.appiconset/Contents.json', J({'images': [{'filename': 'icono.png', 'idiom': 'universal', 'platform': 'ios', 'size': '1024x1024'}], **autor}))
escribe('Assets.xcassets/Fondo.colorset/Contents.json', J({'colors': [{'idiom': 'universal', 'color': {'color-space': 'srgb', 'components': {**dict(zip(('red', 'green', 'blue'), (f'0x{c:02X}' for c in AZUL))), 'alpha': '1.000'}}}], **autor}))

I = lambda n: hashlib.md5(n.encode()).hexdigest()[:24].upper()   # identificadores estables: el proyecto no cambia si nada cambió
q = lambda v: v if re.fullmatch(r'[A-Za-z0-9_./]+', v) else '"' + v.replace('"', '\\"') + '"'
def obj(v, s='\t\t'):
    if isinstance(v, dict): return '{\n' + ''.join(f'{s}\t{q(k)} = {obj(x, s + chr(9))};\n' for k, x in v.items()) + s + '}'
    if isinstance(v, list): return '(\n' + ''.join(f'{s}\t{obj(x, s + chr(9))},\n' for x in v) + s + ')'
    return q(str(v))
FUENTES = {'principal.m': ('sourcecode.c.objc', 'Sources'), 'apple.h': ('sourcecode.c.h', None), 'Info.plist': ('text.plist.xml', None), 'Assets.xcassets': ('folder.assetcatalog', 'Resources'), 'PrivacyInfo.xcprivacy': ('text.xml', 'Resources'), 'www': ('folder', 'Resources')}
de = lambda fase: [I('en ' + n) for n, (_, f) in FUENTES.items() if f == fase]
comun = {'ALWAYS_SEARCH_USER_PATHS': 'NO', 'CLANG_ENABLE_MODULES': 'YES', 'CLANG_ENABLE_OBJC_ARC': 'NO', 'CLANG_WARN_DOCUMENTATION_COMMENTS': 'NO', 'GCC_C_LANGUAGE_STANDARD': 'gnu17', 'IPHONEOS_DEPLOYMENT_TARGET': MIN, 'SDKROOT': 'iphoneos'}
app = {'ASSETCATALOG_COMPILER_APPICON_NAME': 'AppIcon', 'CODE_SIGN_STYLE': 'Automatic', 'CURRENT_PROJECT_VERSION': CODIGO, 'GENERATE_INFOPLIST_FILE': 'NO', 'INFOPLIST_FILE': 'Info.plist', 'LD_RUNPATH_SEARCH_PATHS': ['$(inherited)', '@executable_path/Frameworks'],
       'MARKETING_VERSION': VERSION, 'PRODUCT_BUNDLE_IDENTIFIER': PAQUETE, 'PRODUCT_NAME': '$(TARGET_NAME)', 'SUPPORTED_PLATFORMS': 'iphoneos iphonesimulator', 'SUPPORTS_MACCATALYST': 'NO', 'TARGETED_DEVICE_FAMILY': '1,2'}
pruebas = {'CODE_SIGN_STYLE': 'Automatic', 'GENERATE_INFOPLIST_FILE': 'YES', 'PRODUCT_BUNDLE_IDENTIFIER': PAQUETE + '.pruebas', 'PRODUCT_NAME': '$(TARGET_NAME)', 'TARGETED_DEVICE_FAMILY': '1,2', 'TEST_TARGET_NAME': 'Anden'}   # no van en la app
modo = {'Debug': {'ONLY_ACTIVE_ARCH': 'YES', 'GCC_OPTIMIZATION_LEVEL': '0', 'DEBUG_INFORMATION_FORMAT': 'dwarf'}, 'Release': {'VALIDATE_PRODUCT': 'YES', 'ENABLE_NS_ASSERTIONS': 'NO', 'DEBUG_INFORMATION_FORMAT': 'dwarf-with-dsym'}}
O = {I('en ' + n): {'isa': 'PBXBuildFile', 'fileRef': I(n)} for n, (_, f) in FUENTES.items() if f}
O |= {I(n): {'isa': 'PBXFileReference', 'lastKnownFileType': t, 'path': n, 'sourceTree': '<group>'} for n, (t, _) in FUENTES.items()}
O |= {I('Anden.app'): {'isa': 'PBXFileReference', 'explicitFileType': 'wrapper.application', 'includeInIndex': 0, 'path': 'Anden.app', 'sourceTree': 'BUILT_PRODUCTS_DIR'},
      I('grupo'): {'isa': 'PBXGroup', 'children': [*map(I, FUENTES), I('toques.m'), I('Products')], 'sourceTree': '<group>'}, I('Products'): {'isa': 'PBXGroup', 'children': [I('Anden.app'), I('Pruebas.xctest')], 'name': 'Products', 'sourceTree': '<group>'},
      **{I(f): {'isa': f'PBX{f}BuildPhase', 'buildActionMask': 2147483647, 'files': de(f), 'runOnlyForDeploymentPostprocessing': 0} for f in ('Sources', 'Frameworks', 'Resources')},
      I('destino'): {'isa': 'PBXNativeTarget', 'buildConfigurationList': I('lista app'), 'buildPhases': [I('Sources'), I('Frameworks'), I('Resources')], 'buildRules': [], 'dependencies': [], 'name': 'Anden', 'productName': 'Anden', 'productReference': I('Anden.app'), 'productType': 'com.apple.product-type.application'},
      I('proyecto'): {'isa': 'PBXProject', 'attributes': {'BuildIndependentTargetsInParallel': 'YES', 'LastUpgradeCheck': 2600, 'TargetAttributes': {I('destino pruebas'): {'TestTargetID': I('destino')}}}, 'buildConfigurationList': I('lista proyecto'), 'compatibilityVersion': 'Xcode 14.0', 'developmentRegion': 'es', 'hasScannedForEncodings': 0, 'knownRegions': ['es', 'Base'], 'mainGroup': I('grupo'), 'productRefGroup': I('Products'), 'projectDirPath': '', 'projectRoot': '', 'targets': [I('destino'), I('destino pruebas')]}}
# Pruebas con toques reales en el simulador (ios/pruebas/toques.m)
O |= {I('toques.m'): {'isa': 'PBXFileReference', 'lastKnownFileType': 'sourcecode.c.objc', 'name': 'toques.m', 'path': 'pruebas/toques.m', 'sourceTree': '<group>'}, I('en toques.m'): {'isa': 'PBXBuildFile', 'fileRef': I('toques.m')},
      I('Pruebas.xctest'): {'isa': 'PBXFileReference', 'explicitFileType': 'wrapper.cfbundle', 'includeInIndex': 0, 'path': 'Pruebas.xctest', 'sourceTree': 'BUILT_PRODUCTS_DIR'},
      I('fuentes pruebas'): {'isa': 'PBXSourcesBuildPhase', 'buildActionMask': 2147483647, 'files': [I('en toques.m')], 'runOnlyForDeploymentPostprocessing': 0},
      I('puente'): {'isa': 'PBXContainerItemProxy', 'containerPortal': I('proyecto'), 'proxyType': 1, 'remoteGlobalIDString': I('destino'), 'remoteInfo': 'Anden'}, I('depende'): {'isa': 'PBXTargetDependency', 'target': I('destino'), 'targetProxy': I('puente')},
      I('destino pruebas'): {'isa': 'PBXNativeTarget', 'buildConfigurationList': I('lista pruebas'), 'buildPhases': [I('fuentes pruebas')], 'buildRules': [], 'dependencies': [I('depende')], 'name': 'Pruebas', 'productName': 'Pruebas', 'productReference': I('Pruebas.xctest'), 'productType': 'com.apple.product-type.bundle.ui-testing'}}
for donde, base in (('proyecto', comun), ('app', app), ('pruebas', pruebas)):
    for m in modo: O[I(f'{donde} {m}')] = {'isa': 'XCBuildConfiguration', 'buildSettings': {**base, **(modo[m] if donde == 'proyecto' else {})}, 'name': m}
    O[I(f'lista {donde}')] = {'isa': 'XCConfigurationList', 'buildConfigurations': [I(f'{donde} {m}') for m in modo], 'defaultConfigurationIsVisible': 0, 'defaultConfigurationName': 'Release'}
texto = '// !$*UTF8*$!\n{\n\tarchiveVersion = 1;\n\tclasses = {\n\t};\n\tobjectVersion = 56;\n\tobjects = {\n' + ''.join(f'\t\t{k} = {obj(v)};\n' for k, v in O.items()) + f'\t}};\n\trootObject = {I("proyecto")};\n}}\n'
assert set(re.findall(r'\b[0-9A-F]{24}\b', texto)) == set(O), 'hay referencias sueltas en el proyecto'
escribe('Anden.xcodeproj/project.pbxproj', texto)
ref = f'<BuildableReference BuildableIdentifier="primary" BlueprintIdentifier="{I("destino")}" BuildableName="Anden.app" BlueprintName="Anden" ReferencedContainer="container:Anden.xcodeproj"/>'
prueba = ref.replace(I('destino'), I('destino pruebas')).replace('Anden.app', 'Pruebas.xctest').replace('BlueprintName="Anden"', 'BlueprintName="Pruebas"')
escribe('Anden.xcodeproj/xcshareddata/xcschemes/Anden.xcscheme', f'''<?xml version="1.0" encoding="UTF-8"?>
<Scheme LastUpgradeVersion="2600" version="1.7">
  <BuildAction parallelizeBuildables="YES" buildImplicitDependencies="YES"><BuildActionEntries><BuildActionEntry buildForTesting="YES" buildForRunning="YES" buildForProfiling="YES" buildForArchiving="YES" buildForAnalyzing="YES">{ref}</BuildActionEntry></BuildActionEntries></BuildAction>
  <TestAction buildConfiguration="Debug" selectedDebuggerIdentifier="Xcode.DebuggerFoundation.Debugger.LLDB" selectedLauncherIdentifier="Xcode.DebuggerFoundation.Launcher.LLDB" shouldUseLaunchSchemeArgsEnv="YES"><Testables><TestableReference skipped="NO">{prueba}</TestableReference></Testables></TestAction>
  <LaunchAction buildConfiguration="Debug" selectedDebuggerIdentifier="Xcode.DebuggerFoundation.Debugger.LLDB" selectedLauncherIdentifier="Xcode.DebuggerFoundation.Launcher.LLDB" launchStyle="0" useCustomWorkingDirectory="NO" ignoresPersistentStateOnLaunch="NO" debugDocumentVersioning="YES" allowLocationSimulation="YES"><BuildableProductRunnable runnableDebuggingMode="0">{ref}</BuildableProductRunnable></LaunchAction>
  <ArchiveAction buildConfiguration="Release" revealArchiveInOrganizer="YES"/>
</Scheme>
''')
print(f'Proyecto de Xcode {VERSION} ({CODIGO}) listo en ios/Anden.xcodeproj')
