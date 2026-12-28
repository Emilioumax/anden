set -e; mkdir -p capturas; foto() { adb exec-out screencap -p > "capturas/$1.png"; }
adb install prueba.apk; adb logcat -c; adb shell am start -W -n mx.anden.app/.Principal; sleep 12; foto 1-inicio
adb shell settings put system accelerometer_rotation 0; adb shell settings put system user_rotation 1; sleep 3; foto 2-acostado; adb shell settings put system user_rotation 0; sleep 2
adb shell cmd uimode night yes; sleep 5; foto 3-oscuro
adb shell input keyevent 4; sleep 3; foto 4-despues-de-atras
# Ubicación aproximada, como en Google Play. Si falla no detiene la revisión: se ve en la captura 5.
tocar() { adb shell uiautomator dump /sdcard/v.xml > /dev/null; adb shell cat /sdcard/v.xml | python3 -c "import re,sys; m=re.search(r'(?:text|content-desc)=\"[^\"]*'+re.escape(sys.argv[1])+r'[^>]*bounds=\"\[(\d+),(\d+)\]\[(\d+),(\d+)\]', sys.stdin.read()); a=list(map(int,m.groups())); print((a[0]+a[2])//2,(a[1]+a[3])//2)" "$1" | xargs adb shell input tap; sleep 3; }
( adb shell pm grant mx.anden.app android.permission.ACCESS_COARSE_LOCATION; adb emu geo fix -99.1413 19.4352
  adb shell am start -W -n mx.anden.app/.Principal; sleep 6; tocar 'Sales de'; tocar 'Estaciones cerca'; sleep 30 ) || echo 'No se pudo probar la ubicación'
foto 5-ubicacion-aproximada
if adb logcat -d -b crash | grep -q mx.anden.app; then adb logcat -d -b crash; exit 1; fi
echo 'Sin cierres inesperados'
