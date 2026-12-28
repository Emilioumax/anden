import Icono from '../../componentes/Iconos.jsx';
import { Cinta, Linea } from '../../componentes/Linea.jsx';
import FormaViaje from '../../componentes/FormaViaje.jsx';
import { nombreDe, rotulo } from '../../datos.js';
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
          <details><summary>{plural(medio.length, 'estación intermedia', 'estaciones intermedias')}, unos {Math.max(1, Math.round(p.segundos / 60))} min</summary>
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
  const lista = vigencia(cierres.actualizado, hoy);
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

  return (
    <>
      <header className="cabeza"><h1>Rutas</h1></header>
      <section className="salida compacta"><FormaViaje /></section>
      <div className="franja" />
      {problema && <p className="alerta" role="alert">{problema}</p>}
      {!ruta && !problema && <p className="nota margen">Elige de dónde sales y a dónde vas para ver las rutas.</p>}
      {ruta && (
        <>
          {!horario.abierto && <p className="alerta">El Metro está cerrado ahora. Abre a las {horario.abre}:00.</p>}
          {horario.abierto && horario.restan < ruta.minutos + 40 && <p className="alerta">El servicio termina en {horario.restan} min. Los últimos trenes salen antes de esa hora.</p>}
          {(falla || (cargado && lista.vieja)) && <p className="alerta">{falla ? 'No se pudo cargar la lista de cierres: esta ruta no los considera.' : lista.texto} <a href="#avisos">Ver avisos</a></p>}
          <div className="opciones" role="group" aria-label="Rutas posibles">
            {rutas.map((r, i) => (
              <button key={titulo(r)} type="button" aria-pressed={i === indice} onClick={() => setElegida(i)}>
                <span className="opcion-texto"><span>{titulo(r)}</span><b>{r.minutos} min</b></span>
                <Cinta ruta={r} />
                <small>{r.transbordos ? plural(r.transbordos, 'transbordo', 'transbordos') : 'Sin transbordos'}, {plural(r.recorridas, 'estación', 'estaciones')}</small>
              </button>
            ))}
          </div>
          <div className="acciones">
            <button type="button" className="solo-movil" onClick={() => { setEstacion(null); setConRuta(true); ir('mapa'); }}><Icono n="mapa" />Ver mapa</button>
            <button type="button" aria-pressed={guardada} onClick={alternar}><Icono n="estrella" lleno={guardada} />{guardada ? 'Guardada' : 'Guardar'}</button>
            <button type="button" onClick={compartir}><Icono n="compartir" />Compartir</button>
          </div>
          <section className="bloque" aria-live="polite">
            <h2>Paso a paso</h2>
            <ol className="pasos">{ruta.pasos.map((p, i) => <Paso key={`${indice}-${i}`} p={p} i={i} cerrada={motor.cerrada} />)}</ol>
            <p className="nota">Tiempo aproximado, sin contar la espera del tren. Los transbordos son estimados.{cargado && !falla && !lista.vieja && ` ${lista.texto}`}</p>
          </section>
        </>
      )}
    </>
  );
}
