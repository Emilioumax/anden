import { memo, useEffect, useImperativeHandle, useLayoutEffect, useMemo, useRef } from 'react';
import { lineas, mapa, nombreDe, porEstacion } from '../../datos.js';

const E = mapa.estaciones;
const quieto = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

// Dibujo base: no cambia al mover el mapa, por eso va aparte y memorizado.
const Base = memo(function Base({ linea, ruta, cerrada, cortado, marcadas = '' }) {
  const conMarca = new Set(marcadas.split(' '));
  const enRuta = ruta && new Set(ruta.pasos.flatMap(p => p.ids));
  const enLinea = linea && new Set(lineas.find(l => l.id === linea).estaciones);
  const viva = id => (enRuta ? enRuta.has(id) : enLinea ? enLinea.has(id) : true);
  return (
    <>
      <g className={ruta ? 'vias tenue' : 'vias'}>
        {lineas.map(l => (
          <g key={l.id} className={`via l${l.id}${linea && linea !== l.id ? ' tenue' : ''}`}>
            {mapa.tramos[l.id].map((t, i) => <polyline key={i} points={t} className={cortado?.(l.id, i) ? 'cortado' : undefined} />)}
            {l.id === 'B' && <g className="alma">{mapa.tramos.B.map((t, i) => <polyline key={i} points={t} />)}</g>}
          </g>
        ))}
      </g>
      {ruta && <g className="recorrido">
        {ruta.tramos.map((t, i) => <polyline key={`c${i}`} className="casco" points={mapa.tramos[t.linea][t.i]} />)}
        {ruta.tramos.map((t, i) => <g key={i} className={`via l${t.linea}`}><polyline points={mapa.tramos[t.linea][t.i]} /></g>)}
      </g>}
      {mapa.letreros.map(([id, x, y], i) => (!ruta && (!linea || linea === id)) && (
        <g key={i} className={`letrero l${id}`} style={{ transform: `translate(${x}px,${y}px) scale(max(1, calc(var(--px) * .82)))` }}>
          <circle r="11" /><text y="4.7">{id}</text>
        </g>
      ))}
      {Object.entries(E).map(([id, e]) => {
        const varias = porEstacion.get(id).lineas.length > 1;
        return (
          <g key={id} className={`est${varias ? ' varias' : ''}${viva(id) ? '' : ' apagada'}${cerrada?.(id) ? ' cerrada' : ''}`}>
            <circle cx={e.x} cy={e.y} r={varias ? 6.8 : 4.6} />
            {cerrada?.(id) && <path d={`M${e.x - 4} ${e.y - 4}l8 8m0-8l-8 8`} />}
            {!conMarca.has(id) && <text textAnchor={e.ancla}>{e.renglones.map((r, i) => <tspan key={i} x={e.tx} y={e.ty + i * mapa.renglon}>{r}</tspan>)}</text>}
          </g>
        );
      })}
    </>
  );
});

// Lugares posibles para el nombre alrededor del punto: ángulo, alineación, x, y del primer renglón y desventaja.
const LADOS = [
  [0, 'start', 13, (n, a) => 5 - (n - 1) * a / 2, 0], [180, 'end', -13, (n, a) => 5 - (n - 1) * a / 2, 0],
  [45, 'start', 9, () => 22, 6], [135, 'end', -9, () => 22, 6], [225, 'end', -9, (n, a) => -11 - (n - 1) * a, 6], [315, 'start', 9, (n, a) => -11 - (n - 1) * a, 6],
  [270, 'middle', 0, (n, a) => -15 - (n - 1) * a, 12], [90, 'middle', 0, () => 27, 12],
];
const rumbo = (a, b) => (Math.atan2(E[b].y - E[a].y, E[b].x - E[a].x) * 180 / Math.PI + 360) % 360;
const separacion = (a, b) => { const d = Math.abs(a - b) % 360; return Math.min(d, 360 - d); };
const vecinasDe = id => lineas.flatMap(({ estaciones: o }) => { const i = o.indexOf(id); return i < 0 ? [] : [o[i - 1], o[i + 1]].filter(Boolean); });

// Puntos con nombre a tamaño constante: origen, transbordos, destino o estación elegida.
// El nombre va del lado más alejado de las líneas; izq y der dicen cuánto ocupa, en pixeles.
function marcas(ruta, seleccion) {
  const lista = [];
  const poner = (id, tipo, vecinas) => {
    const extremo = tipo === 'origen' || tipo === 'destino', textos = extremo ? [nombreDe(id)] : E[id].renglones, alto = tipo === 'cambio' ? 14 : 16;
    const ancho = Math.max(...textos.map(t => t.length)) * (tipo === 'cambio' ? 7 : 8) + 4, lineasEn = vecinas.map(v => rumbo(id, v));
    const libre = l => Math.min(...lineasEn.map(r => separacion(r, l[0]))) - l[4];
    const [, ancla, x, y] = (extremo ? LADOS.slice(6) : LADOS).reduce((m, l) => (libre(l) > libre(m) ? l : m));
    lista.push({ id, tipo, ancla, x, y: y(textos.length, alto), textos, alto,
      izq: ancla === 'start' ? 10 : ancla === 'end' ? ancho + 13 : ancho / 2, der: ancla === 'end' ? 10 : ancla === 'start' ? ancho + 13 : ancho / 2 });
  };
  if (ruta) {
    const p = ruta.pasos;
    p.slice(1).forEach((x, i) => poner(x.ids[0], 'cambio', [p[i].ids.at(-2), x.ids[1]]));
    poner(p[0].ids[0], 'origen', [p[0].ids[1]]);
    poner(p.at(-1).ids.at(-1), 'destino', [p.at(-1).ids.at(-2)]);
  }
  if (seleccion) { const i = lista.findIndex(m => m.id === seleccion); if (i >= 0) lista.splice(i, 1); poner(seleccion, 'elegida', vecinasDe(seleccion)); }
  return lista;
}
const Marcado = ({ m }) => (
  <g className={`marcado ${m.tipo}`} style={{ transform: `translate(${E[m.id].x}px,${E[m.id].y}px) scale(var(--px))` }}>
    <circle r={m.tipo === 'cambio' ? 6 : 8.5} />{m.tipo !== 'cambio' && <circle className="centro" r="3" />}
    <text textAnchor={m.ancla}>{m.textos.map((t, i) => <tspan key={i} x={m.x} y={m.y + i * m.alto}>{t}</tspan>)}</text>
  </g>
);

export default function Plano({ estatico, ruta, linea, seleccion, motor, alElegir, margen, disposicion, control }) {
  const svg = useRef(null), v = useRef({ x: 0, y: 0, w: mapa.ancho }), tam = useRef([0, 0]), anima = useRef(0), dedos = useRef(new Map()), gesto = useRef(null);
  const lista = useMemo(() => marcas(ruta, seleccion), [ruta, seleccion]);
  const orillas = useRef(margen); orillas.current = margen;

  function pintar() {
    const s = svg.current, [an, al] = tam.current; if (!s || !an) return;
    const c = v.current, h = c.w * al / an;
    if (!estatico) { // que la red nunca se pierda de vista
      const m = .35;
      c.x = Math.min(mapa.ancho - c.w * m, Math.max(-c.w * (1 - m), c.x));
      c.y = Math.min(mapa.alto - h * m, Math.max(-h * (1 - m), c.y));
    }
    s.setAttribute('viewBox', `${c.x} ${c.y} ${c.w} ${h}`);
    const escala = an / c.w;
    s.style.setProperty('--px', 1 / escala);
    s.dataset.z = escala < .5 ? 0 : escala < .86 ? 1 : 2;
  }
  function mover(meta, suave = true) {
    cancelAnimationFrame(anima.current);
    if (!suave || quieto() || !tam.current[0]) { v.current = { ...meta }; pintar(); return; }
    const de = { ...v.current }, t0 = performance.now();
    const cuadro = t => {
      const k = Math.min(1, (t - t0) / 380), f = 1 - (1 - k) ** 3;
      v.current = { x: de.x + (meta.x - de.x) * f, y: de.y + (meta.y - de.y) * f, w: de.w + (meta.w - de.w) * f };
      pintar();
      if (k < 1) anima.current = requestAnimationFrame(cuadro);
    };
    anima.current = requestAnimationFrame(cuadro);
  }
  const limite = w => Math.min(Math.max(mapa.ancho, mapa.alto * tam.current[0] / (tam.current[1] || 1)) * 1.5, Math.max(tam.current[0] / 3.2, w));
  // En tableta y computadora el panel flota abajo a la izquierda: se deja libre el lado que muestre más grande el mapa.
  function encuadrar(ids, suave, minimo, textos) {
    const [an, al] = tam.current; if (!an) return;
    const { panel, ...resto } = orillas.current ?? {}, o = { arriba: 20, abajo: 20, izq: 20, der: 20, ...resto };
    const alto = panel && svg.current.parentElement.querySelector('.hoja')?.offsetHeight;
    const lugares = [alto ? { ...o, izq: o.izq + panel } : o];
    if (alto) lugares.push({ ...o, abajo: alto + 48 });
    const libre = l => (an - l.izq - l.der) * Math.max(0, al - l.arriba - l.abajo);
    const [mejor] = lugares.map(l => ({ meta: encuadre(l, ids, minimo, textos), libre: libre(l) })).sort((a, b) => (Math.abs(a.meta.w / b.meta.w - 1) < .01 ? b.libre - a.libre : a.meta.w - b.meta.w));
    mover(mejor.meta, suave);
  }
  function encuadre(o, ids, minimo = 0, textos = []) {
    const [an, al] = tam.current;
    const xs = ids.map(i => E[i].x), ys = ids.map(i => E[i].y);
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const alto = Math.max(80, al - o.arriba - o.abajo);
    let izq = o.izq + 16, der = o.der + 16, w, x;
    for (let vez = 0; vez < 6; vez++) { // ensancha las orillas hasta que quepan los nombres
      const util = Math.max(60, an - izq - der);
      w = limite(Math.max((x1 - x0) * an / util, (y1 - y0) * an / alto, minimo || an / 1.3));
      x = (x0 + x1) / 2 - (izq + util / 2) * w / an;
      let li = 0, ld = 0;
      for (const m of textos) { const px = (E[m.id].x - x) * an / w; li = Math.max(li, o.izq - (px - m.izq)); ld = Math.max(ld, px + m.der - (an - o.der)); }
      if (li < 1 && ld < 1) break;
      izq += li; der += ld;
    }
    return { w, x, y: (y0 + y1) / 2 - (o.arriba + alto / 2) * w / an };
  }
  function acercar(f, cx, cy) {
    const [an, al] = tam.current, c = v.current, w = limite(c.w * f), px = cx ?? an / 2, py = cy ?? al / 2;
    return { w, x: c.x + (c.w - w) * px / an, y: c.y + (c.w - w) * py / an };
  }
  function inicial(suave) {
    const [an] = tam.current;
    if (estatico) return mover({ x: 236, y: 347, w: 612 }, false);
    if (ruta) return encuadrar(ruta.pasos.flatMap(p => p.ids), suave, 0, lista);
    if (linea) return encuadrar(lineas.find(l => l.id === linea).estaciones, suave);
    if (an < 700) return encuadrar(['observatorio', 'morelos', 'tlatelolco', 'zapata'], suave);
    return encuadrar(Object.keys(E), suave);
  }

  const primera = useRef(true), acomodar = useRef(null);
  acomodar.current = suave => (seleccion ? encuadrar([seleccion], suave) : inicial(suave)); // siempre con los datos actuales
  useLayoutEffect(() => {
    const mide = () => {
      const { clientWidth: a, clientHeight: b } = svg.current, antes = tam.current;
      if (!a || !b) return;
      tam.current = [a, b];
      if (primera.current || !antes[0]) { primera.current = false; acomodar.current(false); }
      else if (Math.abs(a / antes[0] - 1) > .2) acomodar.current(false); // giró la pantalla
      else { // cambio pequeño, como el teclado: conserva escala y centro
        const c = v.current, x = c.x + c.w / 2, y = c.y + c.w * antes[1] / antes[0] / 2;
        c.w *= a / antes[0]; c.x = x - c.w / 2; c.y = y - c.w * b / a / 2; pintar();
      }
    };
    const o = new ResizeObserver(mide); o.observe(svg.current); mide();
    return () => { o.disconnect(); cancelAnimationFrame(anima.current); };
  }, []);
  useEffect(() => { if (!estatico && !primera.current) inicial(true); }, [ruta, linea]);
  useEffect(() => { if (!estatico && !primera.current) acomodar.current(disposicion.startsWith('grande')); }, [disposicion]); // el panel cambió de lugar
  useEffect(() => { if (seleccion && !estatico) encuadrar([seleccion], true, Math.min(v.current.w, tam.current[0] / .95)); }, [seleccion]);
  useImperativeHandle(control, () => ({ acercar: f => mover(acercar(f)), todo: () => encuadrar(Object.keys(E), true) }));

  // La rueda necesita un escucha no pasivo para evitar que la página se desplace
  useEffect(() => {
    if (estatico) return undefined;
    const s = svg.current, rueda = e => { e.preventDefault(); const r = s.getBoundingClientRect(); mover(acercar(Math.exp(e.deltaY * (e.ctrlKey ? .01 : .0016)), e.clientX - r.left, e.clientY - r.top), false); };
    s.addEventListener('wheel', rueda, { passive: false });
    return () => s.removeEventListener('wheel', rueda);
  }, []);

  const local = e => { const r = svg.current.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  const par = () => { const [a, b] = [...dedos.current.values()]; return { d: Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2 }; };
  function baja(e) {
    if (e.button) return;
    cancelAnimationFrame(anima.current);
    dedos.current.set(e.pointerId, local(e));
    try { svg.current.setPointerCapture(e.pointerId); } catch { /* puntero ya soltado */ }
    gesto.current = dedos.current.size > 1 ? { par: par(), movio: true } : { de: local(e), vista: { ...v.current }, movio: false };
  }
  function mueve(e) {
    if (!dedos.current.has(e.pointerId)) return;
    dedos.current.set(e.pointerId, local(e));
    const g = gesto.current; if (!g) return;
    const u = v.current.w / tam.current[0];
    if (dedos.current.size > 1) {
      const n = par();
      v.current.x -= (n.x - g.par.x) * u; v.current.y -= (n.y - g.par.y) * u;
      v.current = acercar(g.par.d / n.d, n.x, n.y); pintar(); g.par = n;
    } else if (g.de) {
      const [x, y] = local(e), dx = x - g.de[0], dy = y - g.de[1];
      if (Math.hypot(dx, dy) > 6) g.movio = true;
      if (g.movio) { v.current = { ...g.vista, x: g.vista.x - dx * u, y: g.vista.y - dy * u }; pintar(); }
    }
  }
  function sube(e) {
    if (!dedos.current.delete(e.pointerId)) return;
    const g = gesto.current;
    if (dedos.current.size === 1) { gesto.current = { de: [...dedos.current.values()][0], vista: { ...v.current }, movio: true }; return; }
    gesto.current = null;
    if (e.type !== 'pointerup' || !g || g.movio) return;
    const [px, py] = local(e), u = v.current.w / tam.current[0], x = v.current.x + px * u, y = v.current.y + py * u;
    let cual = null, menor = 30 * u;
    for (const [id, p] of Object.entries(E)) { const d = Math.hypot(p.x - x, p.y - y); if (d < menor) { menor = d; cual = id; } }
    alElegir(cual);
  }
  function tecla(e) {
    const c = v.current, paso = c.w * .15, m = { ArrowLeft: [-paso, 0], ArrowRight: [paso, 0], ArrowUp: [0, -paso], ArrowDown: [0, paso] }[e.key];
    if (m) { e.preventDefault(); mover({ ...c, x: c.x + m[0], y: c.y + m[1] }, false); }
    if (e.key === '+' || e.key === '=') mover(acercar(.7));
    if (e.key === '-') mover(acercar(1.4));
  }

  return (
    <svg ref={svg} className="plano" preserveAspectRatio="xMinYMin meet" {...(estatico ? { 'aria-hidden': true } : {
      role: 'group', tabIndex: 0, 'aria-label': 'Mapa de las 12 líneas. Usa las flechas para moverte y más o menos para acercar. También puedes buscar la estación por nombre.',
      onPointerDown: baja, onPointerMove: mueve, onPointerUp: sube, onPointerCancel: sube, onKeyDown: tecla,
    })}>
      <Base linea={ruta ? null : linea} ruta={ruta} cerrada={motor?.cerrada} cortado={motor?.cortado} marcadas={lista.map(m => m.id).join(' ')} />
      {lista.map(m => <Marcado key={m.id} m={m} />)}
    </svg>
  );
}
