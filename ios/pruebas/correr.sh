# Uso: bash ios/pruebas/correr.sh carpeta_compilada   (Linux, con clang y libobjc)
set -e; cd "$(dirname "$0")"; D=$(mktemp -d); mkdir -p $D/www; cp "$1"/{index.html,app.js,app.css,cierres.json,dia.webp,noche.webp} $D/www/
O=$(ls -d /usr/lib/gcc/x86_64-linux-gnu/*/include 2>/dev/null | tail -1)
echo 'void *_NSConcreteGlobalBlock[32], *_NSConcreteStackBlock[32];' | clang -x c -c - -o $D/bloques.o
clang -fobjc-runtime=gcc -fblocks -fconstant-string-class=NSString -I"$O" -I.. -w -g simulado.m $D/bloques.o -o $D/p /usr/lib/x86_64-linux-gnu/libobjc.so.4
$D/p $D; rm -rf $D
