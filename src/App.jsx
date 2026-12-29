import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { crearMotor } from './routing/motor.js';
import { vigentes } from './routing/cierres.js';
import { enCDMX, esDeNoche, estadoHorario } from './horario.js';
import { datos, nombreDe } from './datos.js';
import { limpiezas, useGuardado } from './guardado.js';
import { Contexto } from './contexto.js';
import { enApk, enApp, enIphone, nativo } from './nativo.js';
import Icono from './componentes/Iconos.jsx';
import Selector from './componentes/Selector.jsx';
import Inicio from './features/inicio/Inicio.jsx';
import Rutas from './features/rutas/Rutas.jsx';
import Mapa from './features/mapa/Mapa.jsx';
import Avisos from './features/avisos/Avisos.jsx';
import Perfil from './features/perfil/Perfil.jsx';

const VISTAS = { inicio: 'Inicio', mapa: 'Mapa', rutas: 'Rutas', avisos: 'Avisos', perfil: 'Perfil' };
const esVista = v => Object.keys(VISTAS).includes(v); // VISTAS[v] daría por buenas palabras como "constructor"
const leerVista = () => { const h = location.hash.slice(1); return esVista(h) ? h : 'inicio'; };
const medio = matchMedia('(prefers-color-scheme: dark)');
const oscuroDelSistema = () => { const visor = document.documentElement.dataset.theme; return enApk ? nativo('oscuro') === '1' : visor ? visor === 'dark' : medio.matches; };
const CIELO = { claro: '#87a8c5', oscuro: '#142462' }; // color de arriba de dia.webp y noche.webp, para la barra del sistema
const TITULOS = { origen: '¿De dónde sales?', destino: '¿A dónde vas?', casa: 'Estación de tu casa', trabajo: 'Estación de tu trabajo', escuela: 'Estación de tu escuela', mapa: 'Buscar estación' };

export default function App() {
  const [vista, setVista] = useState(leerVista);
  const [viaje, setViaje] = useGuardado('anden-viaje', limpiezas.viaje);
  const [favoritas, setFavoritas] = useGuardado('anden-favs', limpiezas.viajes);
  const [estacionesFav, setEstacionesFav] = useGuardado('anden-estaciones', limpiezas.estaciones);
  const [recientes, setRecientes] = useGuardado('anden-recientes', limpiezas.viajes);
  const [lugares, setLugares] = useGuardado('anden-lugares', limpiezas.lugares);
  const [ajustes, setAjustes] = useGuardado('anden-ajustes', limpiezas.ajustes);
  const [crudo, setCrudo] = useState(null);
  const [falla, setFalla] = useState(false);
  const [ahora, setAhora] = useState(() => new Date());
  const [campo, setCampo] = useState(null);
  const [estacion, setEstacion] = useState(null);
  const [conRuta, setConRuta] = useState(true);
  const [elegida, setElegida] = useState(null);
  const [aviso, setAviso] = useState('');
  const reloj = useRef(0);

  const ir = useCallback(v => { if (leerVista() === v) setVista(v); else location.hash = v; }, []);
  useEffect(() => {
    const cambio = () => setVista(leerVista());
    addEventListener('hashchange', cambio);
    const minuto = setInterval(() => setAhora(new Date()), 30000);
    return () => { removeEventListener('hashchange', cambio); clearInterval(minuto); };
  }, []);
  useEffect(() => { window.scrollTo(0, 0); }, [vista]);
  useEffect(() => { document.title = vista === 'inicio' ? 'Andén: rutas del Metro CDMX' : `${VISTAS[vista]} | Andén`; }, [vista]);

  // Lista manual de cierres y avisos
  useEffect(() => {
    let ultima = 0;
    const pedir = () => {
      ultima = Date.now();
      fetch('cierres.json', { cache: 'no-store' })
        .then(r => (r.ok ? r.json() : Promise.reject(new Error(r.status))))
        .then(x => { setCrudo(x); setFalla(false); }).catch(() => setFalla(true));
    };
    const alVolver = () => { if (!document.hidden && Date.now() - ultima > 6e5) pedir(); };
    pedir();
    const alLlegar = e => { if (e.data === 'cierres') pedir(); };
    // El aviso de que volvió la señal llega antes de que la red responda: se insiste
    let intentos = [];
    const alConectar = () => { intentos.forEach(clearTimeout); pedir(); intentos = [3000, 15000].map(ms => setTimeout(pedir, ms)); };
    addEventListener('online', alConectar);
    const segundoPlano = enApp || window.ANDEN_VISTA ? null : navigator.serviceWorker;
    segundoPlano?.addEventListener('message', alLlegar);
    document.addEventListener('visibilitychange', alVolver);
    return () => { intentos.forEach(clearTimeout); removeEventListener('online', alConectar); segundoPlano?.removeEventListener('message', alLlegar); document.removeEventListener('visibilitychange', alVolver); };
  }, []);
  const hoy = enCDMX(ahora).iso;
  const cierres = useMemo(() => vigentes(crudo, hoy), [crudo, hoy]);
  const motor = useMemo(() => crearMotor(datos, cierres), [cierres]);
  const horario = useMemo(() => estadoHorario(ahora), [ahora]);

  const [delSistema, setDelSistema] = useState(oscuroDelSistema);
  useEffect(() => {
    const mirar = () => setDelSistema(oscuroDelSistema()), mira = new MutationObserver(mirar);
    medio.addEventListener('change', mirar);
    mira.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    return () => { medio.removeEventListener('change', mirar); mira.disconnect(); };
  }, []);

  const { origen, destino } = viaje;
  const rutas = useMemo(() => (origen && destino ? motor.rutas(origen, destino) : []), [motor, origen, destino]);
  useEffect(() => { setElegida(null); setConRuta(true); }, [origen, destino]);
  const preferida = Math.max(0, rutas.findIndex(r => r.etiquetas.includes(ajustes.prioridad === 'transbordos' ? 'Menos transbordos' : 'Más rápida')));
  const indice = elegida !== null && rutas[elegida] ? elegida : preferida;
  const ruta = rutas[indice] ?? null;
  const problema = !origen || !destino ? ''
    : origen === destino ? 'Origen y destino son la misma estación. Cambia una de las dos.'
    : motor.cerrada(origen) ? `${nombreDe(origen)} está cerrada. Elige otra estación de salida.`
    : motor.cerrada(destino) ? `${nombreDe(destino)} está cerrada. Elige otra estación de llegada.`
    : !ruta ? 'No hay ruta en Metro con los cierres registrados.' : '';

  // Apariencia y tamaño de letra. En automático se oscurece si el celular lo pide o si ya es de noche en la ciudad.
  const oscuro = ajustes.tema === 'sistema' ? delSistema || esDeNoche(ahora) : ajustes.tema === 'oscuro';
  const conEscena = vista === 'inicio' || vista === 'rutas', modo = oscuro ? 'oscuro' : 'claro';
  useLayoutEffect(() => {
    const raiz = document.documentElement, tope = conEscena ? CIELO[modo] : oscuro ? '#0c1226' : '#ffffff';
    raiz.dataset.modo = modo;
    raiz.style.fontSize = `${ajustes.letra * 100}%`; raiz.dataset.letra = ajustes.letra > 1 ? 'grande' : 'normal';
    document.querySelector('meta[name=theme-color]')?.setAttribute('content', tope);
    nativo(`tema:${modo}`);
    if (enApk) nativo(`tope:${tope.slice(1)}`);
  }, [modo, oscuro, conEscena, ajustes.letra]);

  const avisar = useCallback(t => { setAviso(t); clearTimeout(reloj.current); reloj.current = setTimeout(() => setAviso(''), 3500); }, []);
  const verRutas = useCallback(v => {
    if (v) setViaje(v);
    const { origen: o, destino: d } = v ?? viaje;
    if (!o || !d) { setCampo(!o ? 'origen' : 'destino'); return; }
    if (o !== d) setRecientes(r => [{ origen: o, destino: d }, ...r].slice(0, 9).filter((x, i) => i === 0 || x.origen !== o || x.destino !== d).slice(0, 8));
    ir('rutas');
  }, [viaje, setViaje, setRecientes, ir]);

  function elegir(id) {
    const k = campo;
    setCampo(null);
    if (k === 'mapa') setEstacion(id);
    else if (k in lugares) { setLugares(l => ({ ...l, [k]: id })); avisar('Lugar guardado'); }
    else {
      const nuevo = { ...viaje, [k]: id };
      setViaje(nuevo);
      if (vista === 'rutas' && nuevo.origen && nuevo.destino) verRutas(nuevo);
    }
  }
  const usarEstacion = (k, id) => {
    const otro = k === 'origen' ? 'destino' : 'origen', nuevo = { ...viaje, [k]: id };
    if (nuevo[otro] === id) nuevo[otro] = null;
    setViaje(nuevo); setEstacion(null);
    if (nuevo.origen && nuevo.destino) verRutas(nuevo); else { ir('rutas'); }
  };

  // Botón atrás de Android: cierra lo que esté abierto, luego vuelve a Inicio y al final sale.
  useEffect(() => {
    if (!enApk) return undefined;
    window.andenAtras = () => {
      const abierto = document.querySelector('dialog[open]');
      if (abierto) abierto.close();
      else if (vista === 'mapa' && estacion) setEstacion(null);
      else if (vista !== 'inicio') ir('inicio');
      else nativo('salir');
    };
    return () => { delete window.andenAtras; };
  }, [vista, estacion, ir]);

  // iPhone: la barra de secciones es nativa. Se le avisa dónde está la app y ella pide los cambios.
  const pendientes = cierres.avisos.length + cierres.estaciones.length + cierres.tramos.length;
  useEffect(() => {
    if (!enIphone) return undefined;
    document.documentElement.dataset.app = 'iphone';
    window.andenIr = v => { if (esVista(v)) { document.querySelector('dialog[open]')?.close(); ir(v); } };
    return () => { delete window.andenIr; };
  }, [ir]);
  useEffect(() => { if (enIphone) nativo(`seccion:${vista}`); }, [vista]);
  useEffect(() => { if (enIphone) nativo(`avisos:${pendientes}`); }, [pendientes]);

  function borrarTodo() {
    for (const vaciar of [setViaje, setFavoritas, setEstacionesFav, setRecientes, setLugares, setAjustes]) vaciar(null);
    try { Object.keys(localStorage).filter(k => k.startsWith('anden-')).forEach(k => localStorage.removeItem(k)); } catch { /* sin almacenamiento */ }
  }

  const ctx = {
    vista, ir, viaje, setViaje, verRutas, abrirSelector: setCampo, motor, cierres, falla: falla && !crudo, cargado: !!crudo, horario, hoy, avisar,
    rutas, ruta, indice, setElegida, problema, conRuta, setConRuta, estacion, setEstacion, usarEstacion,
    borrarTodo, favoritas, setFavoritas, estacionesFav, setEstacionesFav, recientes, setRecientes, lugares, setLugares, ajustes, setAjustes,
  };
  const Pantalla = { inicio: Inicio, rutas: Rutas, avisos: Avisos, perfil: Perfil }[vista];

  return (
    <Contexto.Provider value={ctx}>
      <div className={`app en-${vista}${conEscena ? ' con-escena' : ''}${vista === 'rutas' && ruta ? ' sin-barra' : ''}`}>
        {conEscena && <div className="escena" aria-hidden="true"><img src={oscuro ? './noche.webp' : './dia.webp'} alt="" /></div>}
        <nav className="barra vidrio" aria-label="Secciones">
          {Object.entries(VISTAS).map(([k, t]) => (
            <a key={k} href={`#${k}`} aria-current={k === vista ? 'page' : undefined}>
              <Icono n={k} /><span>{t}</span>
              {k === 'avisos' && pendientes > 0 && <i className="punto"><span className="oculto">{pendientes} {pendientes === 1 ? 'aviso' : 'avisos'}</span></i>}
            </a>
          ))}
        </nav>
        {Pantalla && <main className="pantalla" key={vista}><Pantalla /></main>}
        <Mapa />
        <p className="toast" role="status" data-ver={!!aviso}>{aviso}</p>
        {campo && <Selector titulo={TITULOS[campo]} alElegir={elegir} alCerrar={() => setCampo(null)} lugares={campo in lugares ? null : lugares}
          recientes={[...new Set([...estacionesFav, ...recientes.flatMap(r => [r.destino, r.origen])])]} />}
      </div>
    </Contexto.Provider>
  );
}
