import { useRef, useState } from 'react';
import Icono from './Iconos.jsx';
import { Lineas } from './Linea.jsx';
import { cercanas, distancia, filtrar, porEstacion } from '../datos.js';
import { useDialogo } from './dialogo.js';
import { hayUbicacion, pedirUbicacion } from '../ubicacion.js';

export default function Selector({ titulo, alElegir, alCerrar, lugares, recientes }) {
  const caja = useRef(null), entrada = useRef(null), encabezado = useRef(null);
  const [texto, setTexto] = useState('');
  const [cerca, setCerca] = useState(null);
  const lista = filtrar(texto);

  // Con teclado se escribe de inmediato. En pantalla táctil no se abre el teclado encima de los recientes.
  useDialogo(caja, () => (matchMedia('(pointer: fine)').matches ? entrada : encabezado).current.focus());

  // Primero la ubicación aproximada, que es rápida pero suele depender de la red. Si no llega, el GPS, que funciona sin internet.
  function ubicar(gps = false) {
    setCerca({ texto: gps ? 'Buscando con el GPS. Es más rápido al aire libre…' : 'Buscando tu ubicación…' });
    pedirUbicacion(gps, p => {
      // Con ubicación aproximada (error de 1 a 3 km) la más cercana está entre las 6 primeras 96 de cada 100 veces
      const vaga = p.error > 500;
      setCerca({ lista: cercanas(p, vaga ? 6 : 3), vaga });
    }, codigo => {
      if (codigo === 1) setCerca({ texto: 'No diste permiso de ubicación. Escribe el nombre de la estación.' });
      else if (!gps) ubicar(true);
      else setCerca({ texto: 'No se pudo obtener tu ubicación. Escribe el nombre de la estación.' });
    });
  }
  const fila = (e, nota) => (
    <li key={e.id}><button type="button" onClick={() => alElegir(e.id)}>
      <span>{e.nombre}{nota && <small>{nota}</small>}</span><Lineas ids={e.lineas} chica />
    </button></li>
  );
  const propios = ['casa', 'trabajo', 'escuela'].filter(k => lugares?.[k]);
  const vistos = (recientes ?? []).filter(id => porEstacion.has(id)).slice(0, 4);

  return (
    <dialog ref={caja} className="selector" aria-label={titulo} onClose={alCerrar}
      onClick={e => e.target === caja.current && caja.current.close()}>
      <div className="selector-cabeza">
        <h2 ref={encabezado} tabIndex={-1}>{titulo}</h2>
        <button type="button" className="redondo" aria-label="Cerrar" onClick={() => caja.current.close()}><Icono n="cerrar" /></button>
        <label className="campo"><Icono n="buscar" />
          <span className="oculto">Nombre de estación o línea</span>
          <input id="buscar-estacion" ref={entrada} autoComplete="off" autoCorrect="off" spellCheck="false" enterKeyHint="go"
            placeholder="Estación o línea" value={texto} onChange={e => setTexto(e.target.value)}
            onKeyDown={e => { if (e.key === 'Enter' && !e.nativeEvent.isComposing && texto.trim() && lista[0]) { e.preventDefault(); alElegir(lista[0].id); } }} />
        </label>
      </div>
      <div className="selector-lista">
        {!texto && (
          <>
            {hayUbicacion && <button type="button" className="ubicar" onClick={() => ubicar()}><Icono n="ubicar" /> Estaciones cerca de mí</button>}
            {cerca?.texto && <p role="status">{cerca.texto}</p>}
            {cerca?.vaga && <p role="status">Tu celular dio una ubicación aproximada. La más cercana puede ser cualquiera de estas:</p>}
            {cerca?.lista && <ul>{cerca.lista.map(e => fila(e, cerca.vaga ? null : `A ${distancia(e.metros)} en línea recta`))}</ul>}
            {propios.length > 0 && <ul>{propios.map(k => fila(porEstacion.get(lugares[k]), k[0].toUpperCase() + k.slice(1)))}</ul>}
            {vistos.length > 0 && <><h3>Recientes</h3><ul>{vistos.map(id => fila(porEstacion.get(id)))}</ul></>}
            <h3>Todas las estaciones</h3>
          </>
        )}
        <ul>{lista.map(e => fila(e))}</ul>
        {!lista.length && <p>No hay ninguna estación con “{texto}”. Prueba con otra palabra o con el número de línea.</p>}
      </div>
    </dialog>
  );
}
