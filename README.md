# Andén 1.1.1

App no oficial para planear viajes en el Metro de la Ciudad de México.

## Verla o publicarla sin instalar nada
La carpeta `listo-para-publicar/` ya está compilada.
- Para verla: abre `index.html` con doble clic. Así no carga los avisos ni funciona sin internet.
- Para publicarla: sube la carpeta completa a un alojamiento de sitios estáticos con https.
  Desde ahí se puede instalar en el celular y funciona sin internet.

## Programar
Necesitas Node.js 22 o más reciente.

En Windows basta con abrir `Abrir Anden.bat`: instala, prueba, compila y abre la app. O a mano:

    npm ci           # instala las versiones exactas de package-lock.json
    npm test         # motor de rutas, horario, cierres y mapa
    npm run dev      # abre la dirección que aparece
    npm run build    # genera dist/, equivalente a listo-para-publicar/

Pruebas en un navegador real, opcionales (Playwright para Python):

    python tests/navegador.py http://127.0.0.1:4173/
    python tests/tableta.py listo-para-publicar     # iPad y computadora: nada cortado ni tapado
    python tests/conexion.py listo-para-publicar    # con internet, sin internet, red atorada y servidor caído

## Publicar en las tiendas
Todo lo que piden las fichas está en `tienda/`: textos, respuestas a los formularios, icono, gráfico y capturas.

1. Escribe tu nombre, correo y sitio en `src/data/contacto.json`, y ejecuta `python scripts/crear_paginas.py`. Aparecen en la app,
   en el aviso de privacidad y en la página de ayuda.
2. Compila con `npm run compilar`: deja la web en `listo-para-publicar/`. Después genera de nuevo los paquetes de Android y iPhone.
3. Ejecuta `python scripts/revisar_tiendas.py`: dice qué falta. Si cambias textos o pantallas, antes baja las capturas de la rama `capturas` de GitHub (las hacen las pruebas automáticas) y ejecuta `python scripts/crear_tienda.py carpeta-de-capturas`.
4. Sube los cambios a https://github.com/Emilioumax/anden. En la pestaña Actions:
   - **Revisar para las tiendas** corre con cada cambio: valida el AAB con la herramienta de Google, abre la app en Android 16, la compila
     con Xcode y la abre en un iPhone y un iPad simulados. Deja capturas.
   - **Publicar el sitio** sube la versión web, el aviso de privacidad y la ayuda a GitHub Pages, y la abre con y sin internet. Se inicia a mano.
   - Las dos empiezan por **Revisar el origen**: vuelve a compilar `src/` y se detiene si `listo-para-publicar/` no es exactamente lo mismo,
     o si alguna dependencia tiene una falla conocida.
5. Sigue `tienda/google-play/formularios.md` y `tienda/app-store/formularios.md`.

La llave de firma no se sube: `.gitignore` la excluye. No la agregues a mano.

## App de Android
`Anden.apk` se instala en Android 7 o más reciente. Dentro lleva la app completa y no necesita internet.

Para generarlo de nuevo después de un cambio (Java JDK 17 o más, Python 3 y `pip install cryptography`):

    python android/construir_apk.py listo-para-publicar Anden.apk
    python android/revisar_apk.py Anden.apk
    python android/construir_aab.py listo-para-publicar Anden.aab    # el que se sube a Google Play
    python android/revisar_aab.py Anden.aab

`listo-para-publicar/` debe tener la versión nueva, y hay que subir la versión en `package.json`.

La llave que firma la app está en `android/firma/`. Lee "Seguridad" antes de mover o compartir esa carpeta.

- `android/java/`: la parte nativa (ventana, botón atrás, compartir, permiso de ubicación).
- `android/dex.py` y `construir_apk.py`: convierten, empaquetan y firman sin el SDK de Android.
- `src/nativo.js` y `src/ubicacion.js`: el puente entre la app web y las de Android y iPhone.

Los dos apuntan a Android 16 (API 36). `Anden.apk` es para repartir por fuera y pide ubicación precisa o aproximada.
`Anden.aab` es para Google Play y solo pide la aproximada: así no hace falta la declaración de ubicación precisa de Google.
Con ubicación aproximada, la app muestra seis estaciones probables, sin distancias.

## App de iPhone
`Anden.ipa` es para iOS 15.4 o más reciente. Lleva la app completa y funciona sin internet. **Sale sin firma de Apple y nunca se ha
probado en un iPhone:** se construyó sin Mac ni Xcode, y aquí solo se pudo revisar su lógica con clases simuladas.

Para instalarla con Sideloadly: conecta el iPhone por cable, arrastra `Anden.ipa`, escribe tu Apple ID y toca Start. En el iPhone:
Ajustes > Privacidad y seguridad > Modo de desarrollador; y Ajustes > General > VPN y gestión de dispositivos > confiar en tu Apple ID.
Con un Apple ID gratuito dura 7 días y hay que instalarla otra vez, sin borrarla para no perder los datos.

Para generarla de nuevo y revisarla (clang, lld y Pillow; las pruebas, en Linux):

    python ios/construir_ipa.py listo-para-publicar Anden.ipa
    python tests/iphone.py Anden.ipa
    bash ios/pruebas/correr.sh listo-para-publicar

- `ios/principal.m`: la parte nativa. `ios/apple.h` y `ios/sdk/`: lo mínimo de Apple, declarado a mano.

### Para la App Store
Este IPA no sirve: Apple exige compilar con Xcode 26 o más reciente. Para eso está `ios/Anden.xcodeproj`, que usa el mismo `principal.m`.
Ábrelo en una Mac, elige tu equipo en Signing y usa Product > Archive. Si cambia la versión web, genéralo de nuevo:

    python ios/crear_proyecto.py listo-para-publicar

**Todavía no se ha compilado con Xcode.** La primera vez puede marcar errores: "Revisar para las tiendas" en GitHub los muestra sin necesitar una Mac.

## Seguridad
Qué protege a la app de Android:
- No tiene permiso de internet y solo abre los cuatro archivos que lleva dentro.
- Una política de contenido impide ejecutar código que no venga en el APK.
- Compartir, ubicación y el botón atrás solo responden a la propia app.
- Los enlaces externos se abren en el navegador, solo con https y solo si los tocas.
- Los datos no se copian a respaldos ni a otro teléfono. En Perfil se pueden borrar todos.
- `cierres.json` se revisa al leerlo: lo que no cumple el formato se descarta.

Antes de repartir una versión nueva, pasa estas dos revisiones (la segunda usa Playwright para Python):

    python android/revisar_apk.py Anden.apk -v
    python tests/seguridad.py Anden.apk

### La llave de firma
Quien tenga `anden.p12` y su contraseña puede firmar una app falsa que se instale como actualización de la tuya.
Si se pierden, para actualizar habría que desinstalar la app.
1. Guarda la contraseña de `android/firma/clave.txt` en un gestor de contraseñas.
2. Guarda una copia de `anden.p12` fuera de la computadora, separada de la contraseña.
3. Borra `clave.txt`. Al generar el APK, el programa te pedirá la contraseña.

### Al publicar la versión web
Usa https y, si el alojamiento lo permite, agrega el encabezado `Content-Security-Policy: frame-ancestors 'none'`:
impide que otra página muestre la app dentro de la suya, y no se puede poner desde el HTML.

## Seguridad
Se revisó el 29 de diciembre de 2026 con la guía de Cloudflare (`cloudflare/security-audit-skill`). Lo que hay que conservar:
- En `.github/workflows/`, las acciones y los programas ajenos van fijados por su huella. La tarea que publica el sitio no instala nada de terceros.
- Las tareas que usan programas de terceros no tienen permiso de escribir. Lo que entregan pasa por `.github/pasar_capturas.py`.
- Si algo elige una sección o un ajuste con texto de la dirección o del almacenamiento, compáralo con una lista cerrada. `tests/ataque.py` lo prueba.
- La web comparte su almacenamiento con cualquier otra página de `emilioumax.github.io`. Publica ahí solo proyectos de confianza, o usa un dominio propio.

    python tests/ataque.py listo-para-publicar enlaces    # también: guardado, lista

## Estructura
- `src/routing/`: cálculo de rutas (Dijkstra) y cierres, sin React.
- `src/features/`: inicio, rutas, mapa, estaciones, avisos y perfil.
- `src/componentes/`: piezas compartidas.
- `src/data/`: estaciones y tiempos del GTFS, y el dibujo del mapa.
- `scripts/convertir_gtfs.py`: genera los datos desde un GTFS nuevo.
- `scripts/crear_mapa.py`: genera el plano esquemático.
- `scripts/crear_iconos.py`: genera los iconos de la web, Android, iPhone y las tiendas.
- `scripts/crear_paginas.py`: genera el aviso de privacidad y la página de ayuda desde `src/data/`.
- `public/dia.webp` y `public/noche.webp`: el andén de fondo. Es un dibujo propio, hecho con `scripts/escena/`; no es una estación real.
- `scripts/crear_tienda.py`: genera las fichas y las imágenes de `tienda/` a partir de capturas reales de cada teléfono.

La navegación usa el hash de la dirección (`#mapa`), sin React Router: son cinco pantallas y así hay una dependencia menos.

## Avisos y cierres
Edita `public/cierres.json` y cambia `actualizado` cada vez que lo revises. `desde` y `hasta` son opcionales:
lo vencido desaparece solo.

    { "actualizado": "AAAA-MM-DD",
      "estaciones": ["Sevilla", { "nombre": "Merced", "desde": "AAAA-MM-DD", "hasta": "AAAA-MM-DD" }],
      "tramos": [{ "linea": "1", "de": "Observatorio", "a": "Tacubaya" }],
      "avisos": [{ "titulo": "...", "texto": "...", "linea": "3", "fuente": "...", "url": "https://..." }] }

Si la app ya está publicada, basta con reemplazar ese archivo: quien tenga internet lo recibe al abrirla.
En el APK la lista va incluida y solo cambia con una versión nueva.
Después de 7 días sin revisar, la app avisa en Inicio, Rutas y Avisos que la lista puede haber cambiado.

## Con y sin internet
- APK: lleva todo dentro. Funciona igual con o sin conexión.
- Web: la primera visita necesita internet. Después abre sin conexión, y si la red no responde en 2.5 segundos usa lo guardado.
- Al publicar una versión nueva, cambia el número en `public/sw.js` (`CACHE`), `src/datos.js` y `package.json`.

## Antes de lanzar
- [ ] Lo que marque `python scripts/revisar_tiendas.py`.
- [ ] Alguien que revise los cierres cada semana, y a diario cuando haya obras.
- [ ] Prueba en teléfonos reales: Android 7 a 16 y iPhone.
- [ ] Horario del 31 de diciembre confirmado por el Metro.

Para Google Play: cuenta de desarrollador verificada y, si es personal y nueva, prueba cerrada con 12 personas durante 14 días seguidos.
Para la App Store: cuenta de pago de Apple y una Mac con Xcode, propia o prestada.

## Pendiente
- Medir los transbordos: hoy son 5 min estimados, 10 en Atlalilco.
- Accesibilidad de cada estación: falta una fuente verificada.
- Estado en vivo: no se encontró una API pública del Metro.
- Cuentas y notificaciones: requieren servidor.

Tipografía: Fira Sans, licencia OFL (`src/fuentes/OFL.txt`).
