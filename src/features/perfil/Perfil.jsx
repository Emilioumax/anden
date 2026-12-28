import { useEffect, useState } from 'react';
import Icono from '../../componentes/Iconos.jsx';
import Privacidad from '../../componentes/Privacidad.jsx';
import contacto from '../../data/contacto.json';
import { DATOS_AL, VERSION, nombreDe } from '../../datos.js';
import { useApp } from '../../contexto.js';
import { enApp, nativo } from '../../nativo.js';

let instalador = null; // el navegador lo ofrece una sola vez, a veces antes de abrir esta pantalla
addEventListener('beforeinstallprompt', e => { e.preventDefault(); instalador = e; dispatchEvent(new Event('anden-instalable')); });

function Opciones({ titulo, valor, opciones, alCambiar }) {
  return (
    <fieldset><legend>{titulo}</legend>
      <div className="segmentos">{opciones.map(([v, t]) => (
        <label key={v}><input type="radio" name={titulo} checked={valor === v} onChange={() => alCambiar(v)} /><span>{t}</span></label>
      ))}</div>
    </fieldset>
  );
}
function Instalar() {
  const [listo, setListo] = useState(!!instalador);
  useEffect(() => { const f = () => setListo(true); addEventListener('anden-instalable', f); return () => removeEventListener('anden-instalable', f); }, []);
  if (enApp || window.ANDEN_VISTA || matchMedia('(display-mode: standalone)').matches) return null;
  return (
    <section className="bloque">
      <h2>Instalar en tu celular</h2>
      {listo ? <button type="button" className="boton" onClick={async () => { await instalador?.prompt(); instalador = null; setListo(false); }}>Instalar Andén</button>
        : <p className="nota">En iPhone: abre el menú Compartir de Safari y toca “Agregar a inicio”. En Android: menú de Chrome y “Instalar aplicación”.</p>}
    </section>
  );
}

export default function Perfil() {
  const { ajustes, setAjustes, lugares, setLugares, abrirSelector, recientes, setRecientes, favoritas, setFavoritas, viaje, ruta, avisar, borrarTodo } = useApp();
  const [seguro, setSeguro] = useState(false);
  const [leyendo, setLeyendo] = useState(false);
  const pon = k => v => setAjustes(a => ({ ...a, [k]: v }));

  async function reportar() {
    const texto = [...(contacto.correo ? [`Para: ${contacto.correo}`] : []), `Andén ${VERSION}, datos del ${DATOS_AL}`, `Pantalla ${innerWidth}×${innerHeight}`, navigator.userAgent,
      `Viaje: ${nombreDe(viaje.origen) || '-'} a ${nombreDe(viaje.destino) || '-'}`, `Salió: ${ruta ? `${ruta.minutos} min, líneas ${ruta.pasos.map(p => p.linea).join(', ')}` : 'sin ruta'}`, 'Esperaba: '].join('\n');
    if (enApp) { nativo(`compartir:${texto}`); return; }
    try { await navigator.clipboard.writeText(texto); avisar('Reporte copiado. Pégalo y completa qué esperabas'); } catch { avisar('No se pudo copiar el reporte'); }
  }
  return (
    <>
      <header className="cabeza"><h1>Perfil</h1></header>
      <section className="bloque">
        <h2>Tus lugares</h2>
        <ul className="filas">{[['casa', 'Casa'], ['trabajo', 'Trabajo'], ['escuela', 'Escuela']].map(([k, t]) => (
          <li key={k}>
            <button type="button" onClick={() => abrirSelector(k)}><Icono n={k} /><span><b>{t}</b><small>{nombreDe(lugares[k]) || 'Elegir estación'}</small></span></button>
            {lugares[k] && <button type="button" className="redondo" aria-label={`Quitar ${t}`} onClick={() => setLugares(l => ({ ...l, [k]: null }))}><Icono n="cerrar" /></button>}
          </li>
        ))}</ul>
      </section>
      <section className="bloque">
        <h2>Preferencias</h2>
        <Opciones titulo="Mostrar primero" valor={ajustes.prioridad} opciones={[['rapida', 'Más rápida'], ['transbordos', 'Menos transbordos']]} alCambiar={pon('prioridad')} />
        <Opciones titulo="Apariencia" valor={ajustes.tema} opciones={[['sistema', 'Automática'], ['claro', 'Clara'], ['oscuro', 'Oscura']]} alCambiar={pon('tema')} />
        <Opciones titulo="Tamaño de letra" valor={ajustes.letra} opciones={[[1, 'Normal'], [1.15, 'Grande'], [1.3, 'Muy grande']]} alCambiar={pon('letra')} />
      </section>
      <Instalar />
      <section className="bloque">
        <h2>Tus viajes guardados</h2>
        <p className="nota">{favoritas.length} en favoritos y {recientes.length} en el historial. Solo están en este dispositivo.</p>
        <div className="acciones">
          <button type="button" disabled={!recientes.length} onClick={() => { const antes = recientes; setRecientes([]); avisar(`Historial borrado (${antes.length})`); }}>Borrar historial</button>
          <button type="button" disabled={!favoritas.length} onClick={() => { setFavoritas([]); avisar('Favoritos borrados'); }}>Borrar favoritos</button>
          <button type="button" className="peligro" onBlur={() => setSeguro(false)}
            onClick={() => { if (!seguro) { setSeguro(true); return; } setSeguro(false); borrarTodo(); avisar('Se borró todo lo que Andén guardaba'); }}>
            {seguro ? 'Toca otra vez para borrar todo' : 'Borrar todos mis datos'}</button>
        </div>
      </section>
      <section className="bloque">
        <h2>Acerca de Andén</h2>
        <p>App independiente. No es oficial ni tiene relación con el Sistema de Transporte Colectivo Metro o el Gobierno de la Ciudad de México.</p>
        <p><b>Privacidad.</b> No hay cuentas, anuncios ni rastreo. Tus viajes y lugares se guardan en este dispositivo. Tu ubicación solo se usa para encontrar la estación más cercana: Andén no la guarda ni la envía.</p>
        <p><b>Datos.</b> Estaciones y tiempos por tramo del <a href="https://datos.cdmx.gob.mx/dataset/gtfs" target="_blank" rel="noopener noreferrer">GTFS del Gobierno de la Ciudad de México</a>. Transbordos estimados. Mapa esquemático, no a escala. Revisión: {DATOS_AL}.</p>
        <div className="acciones">
          <button type="button" onClick={() => setLeyendo(true)}>Aviso de privacidad</button>
          <button type="button" onClick={reportar}>{enApp ? 'Enviar' : 'Copiar'} reporte de error</button>
        </div>
        {contacto.correo && <p>Contacto: {contacto.correo}</p>}
        <p className="nota">Versión {VERSION}</p>
      </section>
      {leyendo && <Privacidad alCerrar={() => setLeyendo(false)} />}
    </>
  );
}
