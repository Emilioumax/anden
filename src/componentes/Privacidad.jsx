import { useRef } from 'react';
import Icono from './Iconos.jsx';
import { useDialogo } from './dialogo.js';
import privacidad from '../data/privacidad.json';
import contacto from '../data/contacto.json';

// El mismo texto de la página pública (scripts/crear_paginas.py), dentro de la app y disponible sin internet
export default function Privacidad({ alCerrar }) {
  const caja = useRef(null), titulo = useRef(null);
  useDialogo(caja, () => titulo.current.focus());
  return (
    <dialog ref={caja} className="selector lectura" aria-label="Aviso de privacidad" onClose={alCerrar} onClick={e => e.target === caja.current && caja.current.close()}>
      <div className="selector-cabeza">
        <h2 ref={titulo} tabIndex={-1}>Aviso de privacidad</h2>
        <button type="button" className="redondo" aria-label="Cerrar" onClick={() => caja.current.close()}><Icono n="cerrar" /></button>
      </div>
      <div className="selector-lista">
        <p>Vigente desde el {privacidad.vigente}.</p>
        <p>{privacidad.intro}</p>
        {privacidad.secciones.map(([t, p]) => <section key={t}><h3>{t}</h3><p>{p}</p></section>)}
        {contacto.correo && <section><h3>Contacto</h3><p>{contacto.responsable && `${contacto.responsable}, `}{contacto.correo}</p></section>}
      </div>
    </dialog>
  );
}
