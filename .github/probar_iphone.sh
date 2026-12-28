# Abre la app en un iPhone y un iPad simulados y ejecuta ios/pruebas/toques.m
set -e; mkdir -p capturas ~/capturas-anden; APP=salida/Build/Products/Debug-iphonesimulator/Anden.app; fallo=0
for tipo in iPhone iPad; do
  ID=$(xcrun simctl list devices available -j | python3 -c "import json,sys; d=[x for k,v in json.load(sys.stdin)['devices'].items() if 'iOS' in k for x in v if x['name'].startswith('$tipo')]; d.sort(key=lambda x: ('Pro Max' in x['name'] or '13-inch' in x['name'])); print(d[-1]['udid'])")
  xcrun simctl boot "$ID"; xcrun simctl bootstatus "$ID" -b > /dev/null
  xcrun simctl status_bar "$ID" override --time 9:41 --batteryState charged --batteryLevel 100 --wifiBars 3 --cellularBars 4
  xcrun simctl location "$ID" set 19.4352,-99.1413
  xcodebuild test-without-building -project ios/Anden.xcodeproj -scheme Anden -destination "id=$ID" -derivedDataPath salida -resultBundlePath "resultado-$tipo" > "prueba-$tipo.log" 2>&1 || { fallo=1; echo "=== Falló en $tipo"; }
  grep -E "error:|Test Case|Executed|TEST " "prueba-$tipo.log" | tail -25
  # Modo oscuro, y que siga abierta
  xcrun simctl ui "$ID" appearance dark; PID=$(xcrun simctl launch --terminate-running-process "$ID" mx.anden.app | awk '{print $2}'); sleep 8
  xcrun simctl io "$ID" screenshot "capturas/$tipo-oscuro.png"; ps -p "$PID" > /dev/null || { echo "=== La app se cerró en $tipo"; fallo=1; }
  xcrun simctl shutdown "$ID"
done
cp ~/capturas-anden/*.png capturas/ || true
exit $fallo
