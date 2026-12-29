// Letrero de línea: siempre lleva número o letra, para no depender solo del color.
export const Linea = ({ id, chica }) => (
  <span className={`linea l${id}${chica ? ' chica' : ''}`}><span className="oculto">Línea </span>{id}</span>
);
export const Lineas = ({ ids, chica }) => <span className="lineas">{ids.map(l => <Linea key={l} id={l} chica={chica} />)}</span>;

// Cinta del viaje: cada tramo mide lo que dura y lleva el color de su línea.
export function Cinta({ ruta }) {
  return (
    <span className="cinta" aria-hidden="true">
      {ruta.pasos.map((p, i) => (
        <span key={i} className={`trozo l${p.linea}`} style={{ flexGrow: p.segundos }}>{p.linea}</span>
      ))}
    </span>
  );
}

// Los tramos del viaje: barra proporcional al tiempo y, debajo, la línea y sus minutos.
export const minutosDe = p => Math.max(1, Math.round(p.segundos / 60));
export function Tramos({ ruta }) {
  return (
    <ul className="tramos">
      {ruta.pasos.map((p, i) => <li key={i} className={`l${p.linea}`} style={{ flexGrow: p.segundos }}><i /><span><Linea id={p.linea} />{minutosDe(p)} min</span></li>)}
    </ul>
  );
}
