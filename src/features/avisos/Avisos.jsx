import { Linea } from '../../componentes/Linea.jsx';
import { lineas, terminales } from '../../datos.js';
import { vigencia } from '../../routing/cierres.js';
import { Horario } from '../inicio/Inicio.jsx';
import { useApp } from '../../contexto.js';

export default function Avisos() {
  const { cierres, motor, falla, cargado, hoy } = useApp();
  const lista = vigencia(cierres.actualizado, hoy);
  const deLinea = l => {
    const cerradas = l.estaciones.filter(motor.cerrada).length, cortes = cierres.tramos.filter(t => String(t.linea) === l.id);
    return [cerradas && `${cerradas} ${cerradas === 1 ? 'estación cerrada' : 'estaciones cerradas'}`, ...cortes.map(t => `sin servicio de ${t.de} a ${t.a}`)].filter(Boolean).join(', ');
  };
  return (
    <>
      <header className="cabeza"><h1>Avisos</h1><Horario /></header>
      <section className="bloque">
        <p className="en-vivo"><b>Andén no es una app oficial ni tiene información en vivo del Metro.</b> Antes de salir, confirma en <a href="https://x.com/MetroCDMX" target="_blank" rel="noopener noreferrer">@MetroCDMX</a> o en <a href="https://www.metro.cdmx.gob.mx" target="_blank" rel="noopener noreferrer">metro.cdmx.gob.mx</a>.</p>
        {falla && <p className="alerta" role="alert">No se pudo cargar la lista de avisos y cierres. Las rutas no los consideran.</p>}
        {motor.problemas.map(p => <p className="alerta" role="alert" key={p}>Error en la lista de cierres: {p}</p>)}
        <ul className="avisos">{cierres.avisos.map((a, i) => (
          <li key={i}>
            <h2>{a.linea && <Linea id={String(a.linea)} />}{a.titulo}</h2><p>{a.texto}</p>
            {a.url && <p><small>Fuente: <a href={a.url} target="_blank" rel="noopener noreferrer">{a.fuente || a.url}</a></small></p>}
          </li>
        ))}</ul>
      </section>
      <section className="bloque">
        <h2>Cierres por línea</h2>
        <p className="nota">{falla ? 'Sin lista de cierres.' : !cargado ? 'Cargando…' : !lista.fecha ? 'Lista sin revisar.'
          : `Lista hecha a mano, revisada el ${lista.fecha}.${lista.vieja ? ` Tiene ${lista.dias} días: puede estar desactualizada.` : ''}`}</p>
        <ul className="por-linea">{lineas.map(l => {
          const que = deLinea(l);
          return <li key={l.id}><Linea id={l.id} /><span><b>{terminales(l).join(' a ')}</b><small className={que ? 'mal' : ''}>{falla || !cargado ? 'Sin información' : que ? que[0].toUpperCase() + que.slice(1) : 'Sin cierres registrados'}</small></span></li>;
        })}</ul>
      </section>
      <section className="bloque">
        <h2>Horario y tarifa</h2>
        <table><tbody>
          <tr><th scope="row">Lunes a viernes</th><td>5:00 a 24:00</td></tr>
          <tr><th scope="row">Sábados</th><td>6:00 a 24:00</td></tr>
          <tr><th scope="row">Domingos y festivos</th><td>7:00 a 24:00</td></tr>
          <tr><th scope="row">24 y 31 de diciembre</th><td>hasta las 23:00</td></tr>
        </tbody></table>
        <p>El viaje cuesta $5 y los transbordos entre líneas están incluidos.</p>
        <p><small>Fuente: <a href="https://mexicocity.cdmx.gob.mx/e/getting-around/using-the-metro/?lang=es" target="_blank" rel="noopener noreferrer">Gobierno de la Ciudad de México</a>, consultado el 25 de diciembre de 2026.</small></p>
      </section>
    </>
  );
}
