import Icono from './Iconos.jsx';
import { rotulo } from '../datos.js';
import { useApp } from '../contexto.js';

export default function FormaViaje() {
  const { viaje, setViaje, abrirSelector } = useApp();
  const campo = (k, texto, vacio) => (
    <button type="button" className={`parada ${k}`} onClick={() => abrirSelector(k)}>
      <small>{texto}</small><b className={viaje[k] ? '' : 'vacio'}>{rotulo(viaje[k]) || vacio}</b>
    </button>
  );
  return (
    <div className="forma">
      {campo('origen', 'Sales de', 'Elige una estación')}
      {campo('destino', 'Llegas a', 'Elige una estación')}
      <button type="button" className="redondo invertir" aria-label="Invertir origen y destino"
        onClick={() => setViaje(v => ({ origen: v.destino, destino: v.origen }))}><Icono n="invertir" /></button>
    </div>
  );
}
