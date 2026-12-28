import { enIphone, nativo } from './nativo.js';

export const hayUbicacion = enIphone || (!window.ANDEN_VISTA && 'geolocation' in navigator);

// Llama a si({ lat, lon, error }), con el error en metros, o a no(codigo): 1 sin permiso, 2 sin señal, 3 tardó demasiado.
export function pedirUbicacion(gps, si, no) {
  if (!enIphone) {
    navigator.geolocation.getCurrentPosition(p => si({ lat: p.coords.latitude, lon: p.coords.longitude, error: p.coords.accuracy }), e => no(e.code),
      { enableHighAccuracy: gps, timeout: gps ? 25000 : 6000, maximumAge: 60000 });
    return;
  }
  // En iPhone la página no puede pedirla: la pide la app. El tiempo incluye lo que la persona tarda en dar permiso.
  const fin = f => { clearTimeout(reloj); delete window.andenUbicacion; f(); };
  const reloj = setTimeout(() => fin(() => no(3)), gps ? 30000 : 20000);
  window.andenUbicacion = (codigo, lat, lon, error) => fin(() => (codigo ? no(codigo) : si({ lat, lon, error })));
  nativo(gps ? 'ubicar:gps' : 'ubicar:red');
}
