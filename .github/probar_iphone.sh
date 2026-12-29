# Abre la app en un iPhone y un iPad simulados y ejecuta ios/pruebas/toques.m
set -e
# Siempre a las 10:30 de la mañana en la Ciudad de México: así el resultado no cambia según la hora en que se pruebe
REAL=$(date +%s); DIA=$(TZ=America/Mexico_City date -v10H -v30M -v0S +%s)
sudo systemsetup -setusingnetworktime off > /dev/null 2>&1 || true; sudo date -u "$(date -u -r "$DIA" +%m%d%H%M%Y.%S)" || true; PUESTA=$(date +%s)
trap 'sudo date -u "$(date -u -r $((REAL + $(date +%s) - PUESTA)) +%m%d%H%M%Y.%S)" > /dev/null || true; sudo systemsetup -setusingnetworktime on > /dev/null 2>&1 || true' EXIT
echo "Hora de la prueba: $(TZ=America/Mexico_City date)"
mkdir -p capturas ~/capturas-anden; APP=salida/Build/Products/Debug-iphonesimulator/Anden.app; fallo=0
for tipo in iPhone iPad; do
  ID=$(xcrun simctl list devices available -j | python3 -c "import json,sys; d=[x for k,v in json.load(sys.stdin)['devices'].items() if 'iOS' in k for x in v if x['name'].startswith('$tipo')]; d.sort(key=lambda x: ('Pro Max' in x['name'] or '13-inch' in x['name'])); print(d[-1]['udid'])")
  xcrun simctl boot "$ID"; xcrun simctl bootstatus "$ID" -b > /dev/null
  xcrun simctl status_bar "$ID" override --time 9:41 --batteryState charged --batteryLevel 100 --wifiBars 3 --cellularBars 4
  xcrun simctl location "$ID" set 19.4352,-99.1413
  xcodebuild test-without-building -project ios/Anden.xcodeproj -scheme Anden -destination "id=$ID" -derivedDataPath salida -resultBundlePath "resultado-$tipo" > "prueba-$tipo.log" 2>&1 || { fallo=1; echo "=== Falló en $tipo"; }
  grep -E "error:|Test Case|Executed|TEST " "prueba-$tipo.log" | tail -25
  # Viajes y lugares fuera de las copias de iCloud: la marca está en la carpeta donde la página los guarda
  D="$(xcrun simctl get_app_container "$ID" mx.anden.app data)/Library"; echo "Marcas de WebKit en $tipo: $(xattr "$D/WebKit" | tr '\n' ' ')"; echo "Guardado en: $(cd "$D" && find . -iname '*localstorage*' | head -3 | tr '\n' ' ')"
  { xattr "$D/WebKit" | grep -qi backup; } && [ -z "$(cd "$D" && find . -iname '*localstorage*' -not -path './WebKit/*')" ] || { echo "=== Lo guardado entraría en las copias de $tipo"; fallo=1; }
  # Modo oscuro, y que siga abierta
  xcrun simctl ui "$ID" appearance dark; PID=$(xcrun simctl launch --terminate-running-process "$ID" mx.anden.app | awk '{print $2}'); sleep 8
  xcrun simctl io "$ID" screenshot "capturas/$tipo-oscuro.png"; ps -p "$PID" > /dev/null || { echo "=== La app se cerró en $tipo"; fallo=1; }
  xcrun simctl shutdown "$ID"
done
cp ~/capturas-anden/*.png capturas/ || true
exit $fallo
