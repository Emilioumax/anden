set -e; mkdir -p capturas; APP=salida/Build/Products/Debug-iphonesimulator/Anden.app
for tipo in iPhone iPad; do
  ID=$(xcrun simctl list devices available -j | python3 -c "import json,sys; d=[x for k,v in json.load(sys.stdin)['devices'].items() if 'iOS' in k for x in v if x['name'].startswith('$tipo')]; d.sort(key=lambda x: ('Pro Max' in x['name'] or '13-inch' in x['name'])); print(d[-1]['udid'])")
  xcrun simctl boot "$ID"; xcrun simctl bootstatus "$ID" -b > /dev/null; xcrun simctl install "$ID" "$APP"
  PID=$(xcrun simctl launch "$ID" mx.anden.app | awk '{print $2}'); sleep 12; xcrun simctl io "$ID" screenshot "capturas/$tipo-claro.png"
  xcrun simctl ui "$ID" appearance dark; sleep 4; xcrun simctl io "$ID" screenshot "capturas/$tipo-oscuro.png"
  ps -p "$PID" > /dev/null || { echo "La app se cerró en $tipo"; exit 1; }
  xcrun simctl shutdown "$ID"
done
