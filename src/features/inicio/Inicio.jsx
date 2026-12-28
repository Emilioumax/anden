import Icono, { Marca } from '../../componentes/Iconos.jsx';
import { Cinta, Linea } from '../../componentes/Linea.jsx';
import FormaViaje from '../../componentes/FormaViaje.jsx';
import Plano from '../mapa/Plano.jsx';
import { lineas, nombreDe, rotulo } from '../../datos.js';
import { vigencia } from '../../routing/cierres.js';
import { useApp } from '../../contexto.js';

const LUGARES = [['casa', 'Casa'], ['trabajo', 'Trabajo'], ['escuela', 'Escuela']];

export function Horario() {
  const { horario: h } = useApp();
  return (
    <span className={`estado ${h.abierto ? 'si' : 'no'}`}>
      {h.abierto ? `${h.cierraAntes ? 'Abierto, hoy cierra a las' : 'Abierto hasta las'} ${h.cierra}:00` : `Cerrado, abre a las ${h.abre}:00`}
    </span>
  );
}

export default function Inicio() {
  const { verRutas, favoritas, recientes, lugares, abrirSelector, viaje, ir, motor, cierres, cargado, falla, hoy, estacionesFav, setEstacion } = useApp();
  const lista = vigencia(cierres.actualizado, hoy);
  const guardada = v => favoritas.some(f => f.origen === v.origen && f.destino === v.destino);
  const viajes = [...favoritas, ...recientes.filter(r => !guardada(r))].slice(0, 6);
  const afectadas = new Set([...cierres.tramos.map(t => String(t.linea)), ...lineas.filter(l => l.estaciones.some(motor.cerrada)).map(l => l.id)]);

  return (
    <>
      <header className="cabeza"><Marca /><h1>Andén</h1><Horario /></header>
      <button type="button" className="ventana" aria-label="Abrir el mapa de la red" onClick={() => ir('mapa')}><Plano estatico /></button>
      <div className="franja" />
      <section className="salida">
        <h2>¿A dónde vas?</h2>
        <FormaViaje />
        <button type="button" className="boton amarillo" onClick={() => verRutas()}>Ver rutas</button>
      </section>
      <section className="bloque">
        <h2>Tus lugares</h2>
        <div className="lugares">
          {LUGARES.map(([k, t]) => (
            <button key={k} type="button" className={lugares[k] ? '' : 'falta'}
              onClick={() => (lugares[k] ? verRutas({ origen: viaje.origen === lugares[k] ? null : viaje.origen, destino: lugares[k] }) : abrirSelector(k))}>
              <Icono n={k} /><b>{t}</b><small>{rotulo(lugares[k]) || 'Agregar'}</small>
            </button>
          ))}
        </div>
      </section>
      <section className="bloque">
        <h2>Tus viajes</h2>
        {viajes.length === 0 && <p className="nota">Aquí aparecerán las rutas que consultes y las que guardes con la estrella.</p>}
        <ul className="viajes">
          {viajes.map(v => {
            const r = motor.rutas(v.origen, v.destino)[0];
            return (
              <li key={v.origen + v.destino}><button type="button" onClick={() => verRutas(v)}>
                <span className="viaje-texto">
                  <b>{rotulo(v.origen)} a {rotulo(v.destino)}</b>
                  {guardada(v) && <span className="fav"><Icono n="estrella" lleno /><span className="oculto">Guardada</span></span>}
                  <span className="min">{r ? `${r.minutos} min` : 'Sin ruta'}</span>
                </span>
                {r && <Cinta ruta={r} />}
              </button></li>
            );
          })}
        </ul>
        {estacionesFav.length > 0 && (
          <div className="fichitas">{estacionesFav.map(id => (
            <button key={id} type="button" onClick={() => { setEstacion(id); ir('mapa'); }}><Icono n="estrella" lleno />{nombreDe(id)}</button>
          ))}</div>
        )}
      </section>
      <section className="bloque">
        <h2>Servicio</h2>
        {cierres.avisos.slice(0, 2).map(a => (
          <a key={a.titulo} className="aviso-corto" href="#avisos">{a.linea ? <Linea id={String(a.linea)} /> : <Icono n="reloj" />}<b>{a.titulo}</b><Icono n="seguir" /></a>
        ))}
        <a className="tablero" href="#avisos">
          <span className="lineas">{lineas.map(l => <span key={l.id} className={afectadas.has(l.id) ? 'afectada' : ''}><Linea id={l.id} /></span>)}</span>
          <span>{falla ? 'No se pudo cargar la lista de cierres.' : !cargado ? 'Cargando cierres…'
            : afectadas.size ? `${afectadas.size === 1 ? 'Una línea tiene' : `${afectadas.size} líneas tienen`} cierres registrados.` : 'Sin cierres registrados.'}{cargado && !falla && <small className={lista.vieja ? 'viejo' : ''}>{lista.texto} No es información en vivo.</small>}</span>
        </a>
      </section>
    </>
  );
}
