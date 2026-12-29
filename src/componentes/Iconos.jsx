const trazos = {
  inicio: <path d="M4 11.5 12 4.5l8 7M6.5 10v9.5h11V10M10 19.5v-5h4v5" />,
  mapa: <><path d="M5 6h7l5 5v3M5 6v5.5L9.5 16H15" /><circle cx="5" cy="6" r="2" /><circle cx="17" cy="16" r="2" /><circle cx="5" cy="11.5" r="0" /></>,
  rutas: <><circle cx="6" cy="18" r="2.2" /><circle cx="18" cy="6" r="2.2" /><path d="M8.2 18H15a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h6.8" /></>,
  avisos: <><path d="M12 4.2 21 19.5H3z" /><path d="M12 10v4.5M12 17v.1" /></>,
  perfil: <><circle cx="12" cy="8.5" r="3.7" /><path d="M4.8 19.8c.8-3.7 3.7-5.8 7.2-5.8s6.4 2.1 7.2 5.8" /></>,
  buscar: <><circle cx="11" cy="11" r="6" /><path d="m15.5 15.5 4.5 4.5" /></>,
  volver: <path d="M14.5 5.5 8 12l6.5 6.5" />,
  cerrar: <path d="m6 6 12 12M18 6 6 18" />,
  invertir: <path d="M8 4.5v15M8 4.5 4.5 8M8 4.5 11.5 8M16 19.5v-15M16 19.5 12.5 16M16 19.5 19.5 16" />,
  estrella: <path d="m12 4 2.45 5 5.55.8-4 3.9.95 5.5L12 16.6l-4.95 2.6.95-5.5-4-3.9 5.55-.8z" />,
  casa: <path d="M4 11.5 12 4.5l8 7M6.5 10v9.5h11V10" />,
  trabajo: <path d="M4 8.5h16v10.5H4zM9 8.5v-3h6v3M4 13h16" />,
  escuela: <path d="M2.5 9.5 12 5l9.5 4.5L12 14zM6.5 11.8V17c3 2.3 8 2.3 11 0v-5.2" />,
  ubicar: <><circle cx="12" cy="12" r="5.5" /><path d="M12 3v3.5M12 17.5V21M3 12h3.5M17.5 12H21" /></>,
  caminar: <><circle cx="13" cy="4.8" r="1.7" /><path d="M9 20.5 11.5 15 10 11.5l.8-3.5 3.2 1.5 1 2.5 2.5 1M10.8 8 7.5 10l-.5 3M11.5 15l3 2 1 3.5" /></>,
  mas: <path d="M12 5v14M5 12h14" />,
  menos: <path d="M5 12h14" />,
  ajustar: <path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" />,
  compartir: <path d="M12 15V4M12 4 8 8M12 4l4 4M5 13v6.5h14V13" />,
  reloj: <><circle cx="12" cy="12" r="8" /><path d="M12 7.5V12l3 2" /></>,
  seguir: <path d="m9 5 7 7-7 7" />,
};
export default function Icono({ n, lleno }) {
  return <svg className="icono" viewBox="0 0 24 24" aria-hidden="true" fill={lleno ? 'currentColor' : 'none'}>{trazos[n]}</svg>;
}
// Marca propia: dos vías que forman una A y la franja amarilla del andén.
export const Marca = () => (
  <svg className="marca" viewBox="0 0 48 48" aria-hidden="true">
    <rect width="48" height="48" rx="11" fill="#2b3ff2" />
    <path d="M12 38 22 10M36 38 26 10" stroke="#fff" strokeWidth="5.5" strokeLinecap="round" />
    <path d="M17.5 29h13" stroke="#ffc91f" strokeWidth="5" strokeLinecap="round" strokeDasharray=".1 6.35" />
  </svg>
);
