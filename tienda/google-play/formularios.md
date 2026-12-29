# Google Play: qué responder

Los textos están en `ficha.txt`. Categoría: **Mapas y navegación**. Precio: gratis. Países: México.

## Contenido de la app
| Pregunta | Respuesta |
|---|---|
| Aviso de privacidad | https://emilioumax.github.io/anden/privacidad.html |
| Acceso a la app | Todas las funciones están disponibles sin acceso especial |
| Anuncios | No contiene anuncios |
| Público objetivo | 13 a 15, 16 a 17 y 18 o más. No marques menores de 13: activa las reglas de apps para familias |
| App de noticias | No |
| App de gobierno | No. Es independiente y no representa a ninguna entidad |
| Funciones financieras | Ninguna |
| Salud | Ninguna función de salud |
| Identificador de publicidad | No lo usa |

## Seguridad de los datos
- ¿Recopila o comparte alguno de los tipos de datos requeridos? **No.** La ubicación, los viajes y los lugares se procesan solo en el teléfono, y Google no cuenta eso como recopilación.
- La app no tiene permiso de internet, así que no puede enviar nada.

## Clasificación de contenido
Categoría "Todos los demás tipos de apps". Violencia, sexo, lenguaje, sustancias, apuestas, compras y contacto entre usuarios: **no**. ¿Comparte la ubicación del usuario con otros usuarios? **No.**

## Permisos
Esta versión solo pide **ubicación aproximada** (`ACCESS_COARSE_LOCATION`), al tocar "Estaciones cerca de mí". No pide la precisa, así que no le toca la declaración que Google exige desde enero de 2027.

## Firma
Al crear la primera versión, Play ofrece firmar por ti.
- **Si nadie ha instalado `Anden.apk` por fuera:** acepta la llave que crea Google. Es lo más sencillo.
- **Si ya lo compartiste:** elige usar tu propia llave (`android/firma/anden.p12`). Con otra llave, esas personas tendrían que desinstalar para actualizar.

## Orden
1. Crea la app con el nombre de `ficha.txt`.
2. Sube `Anden.aab` en **Prueba cerrada** e invita al menos a 12 personas.
3. Llena la ficha y los formularios de arriba.
4. Después de 14 días seguidos con 12 personas inscritas, pide acceso a producción.
