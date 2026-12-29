// Puente con las apps de Android (android/) y iPhone (ios/). En la web no hace nada.
// Órdenes: 'tema:claro', 'tema:oscuro' y 'compartir:texto'. Solo Android: 'oscuro' (responde '1' o '0'), 'tope:color', 'margenes' y 'salir'.
// Las dos: 'ubicar:red' y 'ubicar:gps', que responden después en window.andenUbicacion (ver ubicacion.js).
// Solo iPhone: 'seccion:mapa', 'avisos:3' y 'barra:no' (la barra de secciones es nativa y llama a window.andenIr).
export const enApk = location.hostname === 'appassets.androidplatform.net';
export const enIphone = location.protocol === 'anden:';
export const enApp = enApk || enIphone;
export function nativo(orden) {
  if (!enApp) return null;
  try { return window.prompt('anden', orden); } catch { return null; }
}

// La app llega hasta los bordes de la pantalla: estilos.css usa estos márgenes para no quedar debajo de la hora ni de los botones.
// En iPhone y en la web los da el navegador. En Android llegan aquí, en pixeles físicos, y cambian al girar.
if (enApk) {
  window.andenMargenes = (...lados) => ['--sup', '--der', '--inf', '--izq'].forEach((k, i) => document.documentElement.style.setProperty(k, `${lados[i] / devicePixelRatio}px`));
  const m = nativo('margenes');
  if (m) window.andenMargenes(...m.split(',').map(Number));
}
