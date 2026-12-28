import { useEffect } from 'react';
import { enIphone, nativo } from '../nativo.js';

// Abre un <dialog> al aparecer y lo cierra al irse. En iPhone, mientras está abierto se oculta la barra de secciones.
export function useDialogo(caja, alAbrir) {
  useEffect(() => {
    const d = caja.current;
    if (!d.open) d.showModal();
    if (enIphone) nativo('barra:no');
    alAbrir?.();
    return () => { d.close(); if (enIphone) nativo('barra:si'); };
  }, []);
}
