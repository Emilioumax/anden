import lineas from './data/lineas.json';
import estaciones from './data/estaciones.json';
import andenes from './data/andenes.json';
import conexiones from './data/conexiones.json';
import mapa from './data/mapa.json';
import { limpiar } from './routing/motor.js';

export const VERSION = '1.0.0';
export const DATOS_AL = '25 de diciembre de 2026';
export const datos = { lineas, estaciones, andenes, conexiones };
export { lineas, mapa };

export const porLinea = new Map(lineas.map(l => [l.id, l]));
export const porEstacion = new Map(estaciones.map(e => {
  const suyos = andenes.filter(a => a.estacion === e.id);
  const media = k => suyos.reduce((s, a) => s + a[k], 0) / suyos.length;
  return [e.id, { id: e.id, nombre: e.nombre, lineas: suyos.map(a => a.linea), lat: media('lat'), lon: media('lon') }];
}));
export const nombreDe = id => porEstacion.get(id)?.nombre ?? '';
// Igual, pero permite cortar el renglón después de la diagonal: "Etiopía/Plaza de la Transparencia"
export const rotulo = id => nombreDe(id).replace('/', '/\u200b');
export const alfabeticas = [...porEstacion.values()].sort((a, b) => a.nombre.localeCompare(b.nombre, 'es'));
export const terminales = l => [nombreDe(l.estaciones[0]), nombreDe(l.estaciones.at(-1))];

const segundos = new Map(conexiones.tramos.flatMap(t => [[`${t.de}>${t.a}`, t.segundos], [`${t.a}>${t.de}`, t.segundos]]));
export const minutosEntre = (linea, a, b) => Math.max(1, Math.round((segundos.get(`${linea}-${a}>${linea}-${b}`) ?? 0) / 60));
export const minutosTransbordo = id => {
  const t = conexiones.transbordos.find(x => x.de.endsWith(`-${id}`) && x.de.slice(x.de.indexOf('-') + 1) === id);
  return t ? Math.round(t.segundos / 60) : 0;
};

export function metros(a, b) {
  const r = Math.PI / 180, x = (b.lon - a.lon) * r * Math.cos((a.lat + b.lat) / 2 * r), y = (b.lat - a.lat) * r;
  return Math.hypot(x, y) * 6371000;
}
export const cercanas = (punto, n, excepto = []) => alfabeticas
  .filter(e => !excepto.includes(e.id))
  .map(e => ({ ...e, metros: metros(punto, e) }))
  .sort((a, b) => a.metros - b.metros).slice(0, n);
export const distancia = m => (m < 950 ? `${Math.max(50, Math.round(m / 50) * 50)} m` : `${(m / 1000).toFixed(1)} km`);

// Busca por nombre (sin acentos, cualquier palabra) o por línea: "línea 7", "L7", "7".
export function filtrar(texto) {
  const q = limpiar(texto).replace(/\s+/g, ' ');
  if (!q) return alfabeticas;
  const l = q.match(/^(?:linea |l)?(1[0-2]?|[2-9]|a|b)$/)?.[1]?.toUpperCase();
  if (l && porLinea.has(l) && !/^[ab]$/.test(q)) return porLinea.get(l).estaciones.map(id => porEstacion.get(id));
  const puesto = e => {
    const n = limpiar(e.nombre);
    return n.startsWith(q) ? 0 : n.split(/[\s/-]+/).some((_, i, p) => p.slice(i).join(' ').startsWith(q)) ? 1 : n.includes(q) ? 2 : 9;
  };
  return alfabeticas.map(e => [puesto(e), e]).filter(x => x[0] < 9).sort((a, b) => a[0] - b[0]).map(x => x[1]);
}
