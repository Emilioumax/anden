# App Store: qué responder

Los textos están en `ficha.txt`. Categoría principal: **Navegación**. Secundaria: **Viajes**. Precio: gratis.

## Información de la app
| Campo | Respuesta |
|---|---|
| Identificador | `mx.anden.app` |
| URL de privacidad | https://emilioumax.github.io/anden/privacidad.html |
| URL de soporte | https://emilioumax.github.io/anden/soporte.html |
| Derechos de contenido | Sí usa contenido de terceros: los datos abiertos de la Secretaría de Movilidad. Lee antes "Licencia de los datos", abajo |
| Clasificación por edad | Responde "ninguno" o "no" a todo: queda para todas las edades |
| Cifrado | Ya está declarado en la app: no usa cifrado propio |
| Privacidad de la app | **No se recopilan datos** |

## Licencia de los datos
La página del GTFS (https://datos.cdmx.gob.mx/dataset/gtfs) no muestra una licencia. En 2021 la ciudad informó que su portal usa Creative Commons con atribución y, en algunos casos, solo para uso no comercial. Andén cita la fuente, es gratis y no tiene anuncios, así que cumple con las dos. Pide por escrito a la Secretaría de Movilidad que te confirmen la licencia, y hazlo antes si algún día quieres cobrar o poner anuncios.

## Notas para el revisor
Apple rechaza las apps que son un sitio web empaquetado (regla 4.2). Pega esto en "Notas":

> Andén is an independent, unofficial trip planner for the Mexico City Metro. It is not a website wrapper: the app does not load any website and works entirely offline, including route calculation across 12 lines and 163 stations.
> Native features: tab bar with a notice badge, Home Screen quick actions, system share sheet, Core Location to find nearby stations offline, and Dark Mode support.
> No account is needed. To test: open Rutas, choose Pantitlán and Universidad, and turn on Airplane Mode to confirm that it keeps working. Location is optional and requested only after tapping "Estaciones cerca de mí".
> The app is not affiliated with the Metro or the government. This is stated in the description, in Avisos and in Perfil, with links to the official sources.

Si aun así la rechazan por la 4.2, el siguiente paso es agregar un widget o avisos de llegada, que requieren trabajo en Xcode.

## Capturas
`capturas/` trae las de iPhone de 6.9" y iPad de 13". Muestran las pantallas reales de la app, sin la barra de abajo. Antes de enviar, compáralas con las que genera GitHub en el simulador y cambia las que no coincidan.

## Orden
1. Inscríbete en el Apple Developer Program.
2. Ejecuta "Revisar para las tiendas" en GitHub y corrige lo que marque.
3. En una Mac, abre `ios/Anden.xcodeproj`, elige tu equipo en Signing y usa Product > Archive.
4. Pruébala primero con TestFlight y después envíala a revisión.
