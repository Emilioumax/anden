import { useRef } from 'react';
import Icono from '../../componentes/Iconos.jsx';
import { Cinta, Linea, Tramos, minutosDe } from '../../componentes/Linea.jsx';
import FormaViaje from '../../componentes/FormaViaje.jsx';
import { nombreDe, rotulo } from '../../datos.js';
import { Horario } from '../inicio/Inicio.jsx';
import { useApp } from '../../contexto.js';
import { enApp, nativo } from '../../nativo.js';
import { vigencia } from '../../routing/cierres.js';

const plural = (n, uno, varios) => `${n} ${n === 1 ? uno : varios}`;
const titulo = r => r.etiquetas.map((e, i) => (i ? e.toLowerCase() : e)).join(' y ');

function comoTexto(r, viaje) {
  const pasos = r.pasos.map((p, i) => `${i + 1}. Línea ${p.linea}, dirección ${p.direccion}: de ${p.estaciones[0]} a ${p.estaciones.at(-1)} (${plural(p.estaciones.length - 1, 'estación', 'estaciones')}).`);
  return [`${nombreDe(viaje.origen)} a ${nombreDe(viaje.destino)} en Metro, unos ${r.minutos} min.`, ...pasos].join('\n');
}

function Paso({ p, i, cerrada }) {
  const medio = p.ids.slice(1, -1);
  const estacion = (k, extra) => <>{extra} <b>{rotulo(p.ids[k])}</b>{cerrada(p.ids[k]) && <em> (cerrada, el tren no para)</em>}</>;
  return (
    <>
      {i > 0 && <li className="andando"><Icono n="caminar" /><span>Transborda a la Línea {p.linea}<small>Unos {p.caminata} min caminando, estimado</small></span></li>}
      <li className={`paso l${p.linea}`}>
        <p className="direccion"><Linea id={p.linea} /><span>Dirección <b>{p.direccion}</b></span></p>
        <p className="nodo">{estacion(0, 'Sube en')}</p>
        {medio.length > 0 && (
          <details><summary>{plural(medio.length, 'estación intermedia', 'estaciones intermedias')}, unos {minutosDe(p)}{'\u00a0'}min</summary>
            <ol>{medio.map(id => <li key={id}>{rotulo(id)}{cerrada(id) && <em> (cerrada, el tren no para)</em>}</li>)}</ol>
          </details>
        )}
        <p className="nodo">{estacion(p.ids.length - 1, 'Baja en')}</p>
      </li>
    </>
  );
}

export default function Rutas() {
  const { viaje, rutas, ruta, indice, setElegida, problema, motor, horario, favoritas, setFavoritas, avisar, ir, setConRuta, setEstacion, cierres, cargado, falla, hoy } = useApp();
  const lista = vigencia(cierres.actualizado, hoy), detalle = useRef(null);
  const igual = f => f.origen === viaje.origen && f.destino === viaje.destino;
  const guardada = favoritas.some(igual);

  function alternar() {
    setFavoritas(f => (guardada ? f.filter(x => !igual(x)) : [{ ...viaje }, ...f]));
    avisar(guardada ? 'Ruta quitada de tus viajes' : 'Ruta guardada en tus viajes');
  }
  async function compartir() {
    const text = comoTexto(ruta, viaje);
    if (enApp) { nativo(`compartir:${text}`); return; }
    try {
      if (navigator.share && !window.ANDEN_VISTA) await navigator.share({ text });
      else { await navigator.clipboard.writeText(text); avisar('Ruta copiada'); }
    } catch (e) { if (e.name !== 'AbortError') avisar('No se pudo copiar la ruta'); }
  }

  function bajar() {
    detalle.current.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    detalle.current.focus({ preventScroll: true });
  }

  if (!ruta) {
    return (
      <div className="portada">
        <header className="cabeza"><h1>Rutas</h1><Horario /></header>
        <h2 className="enorme">Elige tu viaje</h2>
        <div className="aire" />
        {problema && <p className="alerta" role="alert">{problema}</p>}
        <section className="vidrio" aria-label="Tu viaje"><FormaViaje /></section>
        <p className="vidrio ayuda">Di de dónde sales y a dónde vas para ver las rutas.</p>
      </div>
    );
  }
  const otra = rutas[(indice + 1) % rutas.length], caminata = ruta.pasos.reduce((s, p) => s + (p.caminata || 0), 0), cambios = ruta.pasos.slice(1).map(p => p.ids[0]);
  return (
    <>
      <div className="portada">
        <header className="cabeza fija">
          <button type="button" className="redondo vidrio" aria-label="Volver a Inicio" onClick={() => ir('inicio')}><Icono n="volver" /></button>
          <h1 className="oculto">Rutas</h1><Horario />
          <button type="button" className="redondo vidrio" aria-label="Compartir" onClick={compartir}><Icono n="compartir" /></button>
        </header>
        <div className="llegada" aria-live="polite">
          <p>Llegas a {rotulo(viaje.destino)} en</p>
          <p className="enorme"><span aria-hidden="true">{ruta.minutos}<small> min</small></span><span className="oculto">{ruta.minutos} min</span></p>
          <p>{ruta.transbordos ? plural(ruta.transbordos, 'transbordo', 'transbordos') : 'Sin transbordos'}, {plural(ruta.recorridas, 'estación', 'estaciones')}</p>
        </div>
        <div className="aire" />
        {!horario.abierto && <p className="alerta">El Metro está cerrado ahora. Abre a las {horario.abre}:00.</p>}
        {horario.abierto && horario.restan < ruta.minutos + 40 && <p className="alerta">El servicio termina en {horario.restan} min. Los últimos trenes salen antes de esa hora.</p>}
        {(falla || (cargado && lista.vieja)) && <p className="alerta">{falla ? 'No se pudo cargar la lista de cierres: esta ruta no los considera.' : lista.texto} <a href="#avisos">Ver avisos</a></p>}
        <p className="rumbo vidrio"><Linea id={ruta.pasos[0].linea} />Dirección {ruta.pasos[0].direccion}</p>
        <section className="vidrio resumen">
          <h2>{rotulo(viaje.origen)} a {rotulo(viaje.destino)}</h2>
          <Tramos ruta={ruta} />
          <div className="datos">
            {cambios.length > 0 && <p><small>{cambios.length > 1 ? 'Transbordas' : 'Transbordas en'}</small><b>{cambios.length > 1 ? `${cambios.length} veces` : rotulo(cambios[0])}</b></p>}
            {caminata > 0 && <p><small>Caminas</small><b>{caminata} min</b></p>}
            {rutas.length > 1 && <button type="button" onClick={() => setElegida(rutas.indexOf(otra))}><small>Otra ruta</small><b>{otra.minutos} min</b></button>}
          </div>
          <p className="nota"><small>Tiempo aproximado, sin contar la espera del tren.</small></p>
        </section>
        <button type="button" className="boton amarillo" onClick={bajar}>Ver paso a paso</button>
      </div>
      <section className="bloque vidrio">
        <h2 ref={detalle} tabIndex={-1}>Paso a paso</h2>
        <ol className="pasos">{ruta.pasos.map((p, i) => <Paso key={`${indice}-${i}`} p={p} i={i} cerrada={motor.cerrada} />)}</ol>
        <p className="nota">Tiempo aproximado, sin contar la espera del tren. Los transbordos son estimados.{cargado && !falla && !lista.vieja && ` ${lista.texto}`}</p>
        <div className="acciones">
          <button type="button" className="solo-movil" onClick={() => { setEstacion(null); setConRuta(true); ir('mapa'); }}><Icono n="mapa" />Ver mapa</button>
          <button type="button" aria-pressed={guardada} onClick={alternar}><Icono n="estrella" lleno={guardada} />{guardada ? 'Guardada' : 'Guardar'}</button>
          <button type="button" aria-label="Cambiar viaje" onClick={() => ir('inicio')}><Icono n="invertir" />Cambiar</button>
        </div>
      </section>
      <section className="bloque vidrio">
        <h2>{rutas.length > 1 ? 'Rutas posibles' : 'Única ruta'}</h2>
        <div className="opciones" role="group" aria-label="Rutas posibles">
          {rutas.map((r, i) => (
            <button key={titulo(r)} type="button" aria-pressed={i === indice} onClick={() => setElegida(i)}>
              <span className="opcion-texto"><span>{titulo(r)}</span><b>{r.minutos} min</b></span>
              <Cinta ruta={r} />
              <small>{r.transbordos ? plural(r.transbordos, 'transbordo', 'transbordos') : 'Sin transbordos'}, {plural(r.recorridas, 'estación', 'estaciones')}</small>
            </button>
          ))}
        </div>
      </section>
    </>
  );
}
