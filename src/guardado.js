import { useCallback, useState } from 'react';
import { crearMotor } from './routing/motor.js';
import { datos, porEstacion } from './datos.js';

const { buscar } = crearMotor(datos);
const aId = x => (porEstacion.has(x) ? x : typeof x === 'string' ? buscar(x)?.id : undefined);

// Limpia lo que venga del almacenamiento: nunca debe romper la app.
export const limpiezas = {
  // Acepta [origen, destino] (prototipo), {origen, destino} con nombres (versión 0.2) o con ids.
  viajes: x => (Array.isArray(x) ? x : []).map(v => {
    const [o, d] = Array.isArray(v) ? v : [v?.origen, v?.destino];
    return { origen: aId(o), destino: aId(d) };
  }).filter((v, i, t) => v.origen && v.destino && v.origen !== v.destino
    && t.findIndex(w => w.origen === v.origen && w.destino === v.destino) === i),
  estaciones: x => [...new Set((Array.isArray(x) ? x : []).map(aId).filter(Boolean))],
  lugares: x => Object.fromEntries(['casa', 'trabajo', 'escuela'].map(k => [k, aId(x?.[k]) ?? null])),
  viaje: x => ({ origen: aId(x?.origen) ?? null, destino: aId(x?.destino) ?? null }),
  ajustes: x => ({
    tema: ['sistema', 'claro', 'oscuro'].includes(x?.tema) ? x.tema : 'sistema',
    letra: [1, 1.15, 1.3].includes(x?.letra) ? x.letra : 1,
    prioridad: x?.prioridad === 'transbordos' ? 'transbordos' : 'rapida',
  }),
};

export function leer(clave, limpiar) {
  try { return limpiar(JSON.parse(localStorage.getItem(clave))); } catch { return limpiar(null); }
}
export function useGuardado(clave, limpiar) {
  const [valor, poner] = useState(() => leer(clave, limpiar));
  const guardar = useCallback(nuevo => poner(previo => {
    const v = limpiar(typeof nuevo === 'function' ? nuevo(previo) : nuevo);
    try { localStorage.setItem(clave, JSON.stringify(v)); } catch { /* sin almacenamiento: dura esta visita */ }
    return v;
  }), [clave, limpiar]);
  return [valor, guardar];
}
