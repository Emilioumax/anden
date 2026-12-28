// Motor de rutas en JavaScript puro, sin React.
export const limpiar = s => s.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().trim();

export function crearMotor({ lineas, estaciones, andenes, conexiones }, cierres = {}) {
  const nodos = new Map(andenes.map(a => [a.id, { ...a, vecinos: [] }]));
  const unir = (x, y, segundos, transbordo) => {
    nodos.get(x).vecinos.push({ n: nodos.get(y), segundos, transbordo });
    nodos.get(y).vecinos.push({ n: nodos.get(x), segundos, transbordo });
  };
  const estacion = new Map(estaciones.map(e => [e.id, e]));
  const linea = new Map(lineas.map(l => [l.id, l]));

  // Cierres: en una estación cerrada no se sube, baja ni transborda (el tren pasa);
  // en un tramo sin servicio no circulan trenes.
  const problemas = [], cerradas = new Set(), cortados = new Set();
  const porNombre = n => estaciones.find(e => limpiar(e.nombre) === limpiar(String(n)));
  for (const x of cierres.estaciones ?? []) {
    const n = x?.nombre ?? x, e = porNombre(n);
    if (e) cerradas.add(e.id); else problemas.push(`Estación desconocida: ${n}`);
  }
  for (const t of cierres.tramos ?? []) {
    const l = linea.get(String(t.linea));
    const i = l?.estaciones.indexOf(porNombre(t.de)?.id), j = l?.estaciones.indexOf(porNombre(t.a)?.id);
    if (!(i >= 0 && j >= 0 && i !== j)) { problemas.push(`Tramo no válido: línea ${t.linea}, ${t.de} a ${t.a}`); continue; }
    for (let k = Math.min(i, j); k < Math.max(i, j); k++) cortados.add(`${l.id}:${k}`);
  }
  conexiones.tramos.forEach(t => {
    const x = nodos.get(t.de), y = nodos.get(t.a);
    if (!cortados.has(`${x.linea}:${Math.min(x.orden, y.orden)}`)) unir(t.de, t.a, t.segundos, false);
  });
  conexiones.transbordos.forEach(t => {
    if (!cerradas.has(nodos.get(t.de).estacion)) unir(t.de, t.a, t.segundos, true);
  });

  function buscar(texto) {
    const q = limpiar(texto);
    if (!q) return undefined;
    const exacta = estaciones.find(e => limpiar(e.nombre) === q);
    const parecidas = estaciones.filter(e => limpiar(e.nombre).startsWith(q));
    return exacta ?? (parecidas.length === 1 ? parecidas[0] : undefined);
  }

  // Dijkstra sobre andenes (estación + línea). Devuelve las aristas del camino.
  function camino(origen, destino, costo) {
    const dist = new Map(), previo = new Map(), abiertos = new Set(nodos.values());
    for (const n of abiertos) dist.set(n, n.estacion === origen ? 0 : Infinity);
    while (abiertos.size) {
      let u;
      for (const n of abiertos) if (!u || dist.get(n) < dist.get(u)) u = n;
      abiertos.delete(u);
      if (dist.get(u) === Infinity) return null;
      if (u.estacion === destino) {
        const aristas = [];
        for (let n = u; previo.has(n); n = previo.get(n).desde) aristas.unshift(previo.get(n));
        return aristas;
      }
      for (const v of u.vecinos) {
        const d = dist.get(u) + costo(u, v);
        if (d < dist.get(v.n)) { dist.set(v.n, d); previo.set(v.n, { ...v, desde: u }); }
      }
    }
    return null;
  }

  function resumir(aristas) {
    const pasos = [];
    const tramos = [];
    let total = 0, espera = 0, transbordos = 0, recorridas = 0;
    for (const a of aristas) {
      total += a.segundos;
      if (a.transbordo) { transbordos++; espera += a.segundos; continue; }
      recorridas++;
      let paso = pasos.at(-1);
      if (!paso || paso.linea !== a.n.linea) {
        const l = linea.get(a.n.linea);
        const terminal = a.n.orden > a.desde.orden ? l.estaciones.at(-1) : l.estaciones[0];
        paso = { linea: l.id, color: l.color, direccion: estacion.get(terminal).nombre,
                 caminata: Math.round(espera / 60), segundos: 0,
                 estaciones: [a.desde.nombre], ids: [a.desde.estacion] };
        pasos.push(paso);
        espera = 0;
      }
      paso.segundos += a.segundos;
      paso.estaciones.push(a.n.nombre);
      paso.ids.push(a.n.estacion);
      tramos.push({ linea: a.n.linea, i: Math.min(a.n.orden, a.desde.orden) });
    }
    return { minutos: Math.round(total / 60), transbordos, recorridas, pasos, tramos };
  }

  function rutas(origen, destino) {
    if (origen === destino || cerradas.has(origen) || cerradas.has(destino)) return [];
    const rapida = camino(origen, destino, (u, v) => v.segundos);
    if (!rapida) return [];
    const pocas = camino(origen, destino, (u, v) => v.segundos + (v.transbordo ? 1e6 : 0));
    const usados = new Set(rapida.filter(a => !a.transbordo).map(a => a.desde.id + a.n.id));
    const otra = camino(origen, destino, (u, v) => v.segundos * (!v.transbordo && usados.has(u.id + v.n.id) ? 2.5 : 1));
    const unicas = new Map();
    for (const [etiqueta, c] of [['Más rápida', rapida], ['Menos transbordos', pocas], ['Alternativa', otra]]) {
      if (!c) continue;
      const clave = c.map(a => a.n.id).join();
      if (etiqueta === 'Alternativa' && unicas.has(clave)) continue; // no es otra ruta: ya está en la lista
      if (!unicas.has(clave)) unicas.set(clave, { etiquetas: [], ...resumir(c) });
      unicas.get(clave).etiquetas.push(etiqueta);
    }
    const lista = [...unicas.values()];
    return lista.filter(r => r.etiquetas.join() !== 'Alternativa' || r.minutos <= lista[0].minutos * 1.4 + 5);
  }

  return {
    buscar, rutas, problemas,
    cerrada: id => cerradas.has(id),
    cortado: (lineaId, i) => cortados.has(`${lineaId}:${i}`),
  };
}
