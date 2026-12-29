import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import Icono from '../../componentes/Iconos.jsx';
import { Linea, Lineas, Tramos } from '../../componentes/Linea.jsx';
import Plano from './Plano.jsx';
import Ficha from '../estaciones/Ficha.jsx';
import { lineas, nombreDe, porEstacion, porLinea, rotulo, terminales } from '../../datos.js';
import { useApp } from '../../contexto.js';

// Mismos límites que en estilos.css
const ancha = matchMedia('(min-width: 56rem) and (min-height: 30.01rem)');
const acostada = matchMedia('(max-height: 30rem) and (min-width: 36rem)');
function useMedio(medio) {
  const [si, setSi] = useState(medio.matches);
  useEffect(() => { const f = () => setSi(medio.matches); medio.addEventListener('change', f); return () => medio.removeEventListener('change', f); }, [medio]);
  return si;
}

export default function Mapa() {
  const { vista, viaje, ruta, conRuta, setConRuta, motor, estacion, setEstacion, abrirSelector, ir } = useApp();
  const [linea, setLinea] = useState(null);
  const control = useRef(null);
  const activa = conRuta ? ruta : null;
  const grande = useMedio(ancha), deLado = useMedio(acostada);
  // En computadora la pantalla de rutas ya muestra el resumen junto al mapa
  const hoja = estacion ? 'ficha' : activa ? (grande && vista === 'rutas' ? null : 'ruta') : linea ? 'linea' : null;
  // El mapa llega hasta los bordes: se descuenta la barra de estado y la de secciones
  const yo = useRef(null), [[sup, inf, k], setBordes] = useState([0, 0, 1]); // k: cuánto creció la letra
  useLayoutEffect(() => {
    const medir = () => { const e = getComputedStyle(yo.current.parentElement), n = [parseFloat(e.paddingTop) || 0, parseFloat(e.paddingBottom) || 0, parseFloat(getComputedStyle(document.documentElement).fontSize) / 16]; setBordes(b => (b.every((x, i) => x === n[i]) ? b : n)); };
    medir(); addEventListener('resize', medir); return () => removeEventListener('resize', medir);
  }, [vista, grande, deLado]);
  const margen = grande ? { arriba: 90, abajo: 40, izq: 30, der: 70, panel: hoja ? 400 : 0 }
    : deLado ? { arriba: sup + 56 * k + 36, abajo: inf + 36, izq: hoja ? 304 * k + 24 : 20, der: 72 }
    : { arriba: sup + 128 * k + 28, abajo: inf + 40, izq: 20, der: 20, debajo: !!hoja };

  function verLinea(id) {
    setEstacion(null); setConRuta(false);
    setLinea(l => (l === id ? null : id));
  }
  return (
    <section ref={yo} className={`mapa${hoja ? ' con-hoja' : ''}`} role={vista === 'mapa' ? 'main' : undefined} aria-label="Mapa">
      {vista === 'mapa' && <h1 className="oculto">Mapa</h1>}
      <Plano ruta={activa} linea={linea} seleccion={estacion} motor={motor} margen={margen} disposicion={`${grande ? (activa && vista === 'rutas' ? 'grande-sin-panel' : 'grande') : deLado ? 'lado' : 'alto'} ${k} ${sup}`} control={control} alElegir={setEstacion} />
      <div className="mapa-arriba">
        <button type="button" className="buscador vidrio" onClick={() => abrirSelector('mapa')}><Icono n="buscar" />Buscar estación</button>
        <div className="mapa-lineas" role="group" aria-label="Resaltar una línea">
          {lineas.map(l => <button key={l.id} type="button" aria-pressed={!activa && linea === l.id} onClick={() => verLinea(l.id)}><Linea id={l.id} /></button>)}
        </div>
      </div>
      <div className="mapa-zoom vidrio">
        <button type="button" aria-label="Acercar" onClick={() => control.current.acercar(.6)}><Icono n="mas" /></button>
        <button type="button" aria-label="Alejar" onClick={() => control.current.acercar(1.65)}><Icono n="menos" /></button>
        <button type="button" aria-label="Ver toda la red" onClick={() => control.current.todo()}><Icono n="ajustar" /></button>
      </div>
      {hoja && (
        <div className={`hoja vidrio hoja-${hoja}`} key={estacion ?? hoja}>
          {hoja === 'ficha' && <Ficha id={estacion} />}
          {hoja === 'ruta' && (
            <>
              <h2>{rotulo(viaje.origen)} a {rotulo(viaje.destino)}</h2>
              <button type="button" className="redondo" aria-label="Quitar la ruta del mapa" onClick={() => setConRuta(false)}><Icono n="cerrar" /></button>
              <Tramos ruta={activa} />
              <p className="hoja-pie"><b>{activa.minutos} min</b><button type="button" className="boton" onClick={() => ir('rutas')}>Ver paso a paso</button></p>
            </>
          )}
          {hoja === 'linea' && (
            <>
              <h2><Linea id={linea} /> {terminales(porLinea.get(linea)).join(' a ')}</h2>
              <button type="button" className="redondo" aria-label="Quitar el resaltado" onClick={() => setLinea(null)}><Icono n="cerrar" /></button>
              <ol className={`recorre l${linea}`}>
                {porLinea.get(linea).estaciones.map(id => (
                  <li key={id}><button type="button" onClick={() => setEstacion(id)}>
                    <span>{nombreDe(id)}{motor.cerrada(id) && <em> (cerrada)</em>}</span><Lineas chica ids={porEstacion.get(id).lineas.filter(l => l !== linea)} />
                  </button></li>
                ))}
              </ol>
            </>
          )}
        </div>
      )}
    </section>
  );
}
