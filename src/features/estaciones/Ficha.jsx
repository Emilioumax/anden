import Icono from '../../componentes/Iconos.jsx';
import { Linea, Lineas } from '../../componentes/Linea.jsx';
import { cercanas, distancia, minutosEntre, minutosTransbordo, nombreDe, rotulo, porEstacion, porLinea } from '../../datos.js';
import { useApp } from '../../contexto.js';

export default function Ficha({ id }) {
  const { setEstacion, usarEstacion, motor, estacionesFav, setEstacionesFav, avisar } = useApp();
  const e = porEstacion.get(id), fav = estacionesFav.includes(id);
  const vecinas = e.lineas.map(l => {
    const o = porLinea.get(l).estaciones, i = o.indexOf(id);
    return { l, terminal: i === 0 || i === o.length - 1, lados: [[i - 1, o[0]], [i + 1, o.at(-1)]].filter(([k]) => o[k]).map(([k, hacia]) => ({ id: o[k], hacia })) };
  });
  const cerca = cercanas(e, 3, [id, ...vecinas.flatMap(v => v.lados.map(x => x.id))]).filter(x => x.metros < 1500);
  const terminal = vecinas.filter(v => v.terminal).map(v => v.l);

  return (
    <article className="ficha-est">
      <h2>{rotulo(id)}</h2>
      <button type="button" className="redondo" aria-label="Cerrar la ficha" onClick={() => setEstacion(null)}><Icono n="cerrar" /></button>
      <p className="ficha-lineas"><Lineas ids={e.lineas} />
        <span>{terminal.length ? terminal.length === 1 ? `Terminal de la Línea ${terminal[0]}` : `Terminal de las líneas ${terminal.slice(0, -1).join(', ')} y ${terminal.at(-1)}` : e.lineas.length > 1 ? 'Estación de transbordo' : `Línea ${e.lineas[0]}`}</span></p>
      {motor.cerrada(id) && <p className="alerta">Cerrada según la lista de cierres. Los trenes pasan sin parar.</p>}
      <div className="acciones">
        <button type="button" className="fuerte" onClick={() => usarEstacion('origen', id)}>Salir de aquí</button>
        <button type="button" className="fuerte" onClick={() => usarEstacion('destino', id)}>Llegar aquí</button>
        <button type="button" aria-pressed={fav} aria-label={fav ? 'Quitar de favoritas' : 'Guardar en favoritas'}
          onClick={() => { setEstacionesFav(f => (fav ? f.filter(x => x !== id) : [...f, id])); avisar(fav ? 'Estación quitada de favoritas' : 'Estación guardada en favoritas'); }}><Icono n="estrella" lleno={fav} /></button>
      </div>
      <h3>Estaciones vecinas</h3>
      <ul className="vecinas">
        {vecinas.flatMap(v => v.lados.map(x => (
          <li key={v.l + x.id}><button type="button" onClick={() => setEstacion(x.id)}>
            <Linea id={v.l} chica /><span><b>{rotulo(x.id)}</b><small>Hacia {nombreDe(x.hacia)}</small></span><span className="min">{minutosEntre(v.l, id, x.id)} min</span>
          </button></li>
        )))}
      </ul>
      {e.lineas.length > 1 && <p>Transbordar aquí toma unos {minutosTransbordo(id)} min (estimado).</p>}
      {cerca.length > 0 && (
        <>
          <h3>Cerca, en línea recta</h3>
          <ul className="vecinas">{cerca.map(c => (
            <li key={c.id}><button type="button" onClick={() => setEstacion(c.id)}><Lineas ids={c.lineas} chica /><span><b>{c.nombre}</b></span><span className="min">{distancia(c.metros)}</span></button></li>
          ))}</ul>
        </>
      )}
      <h3>Servicios y accesibilidad</h3>
      <p className="nota">Todavía no hay datos verificados de elevadores, escaleras eléctricas ni accesos de esta estación.</p>
      <p><a href={`https://www.google.com/maps/search/?api=1&query=${e.lat.toFixed(6)},${e.lon.toFixed(6)}`} target="_blank" rel="noopener noreferrer">Abrir la ubicación en Google Maps</a></p>
    </article>
  );
}
