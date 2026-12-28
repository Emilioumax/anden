// Limpia la lista manual de cierres y deja solo lo vigente en la fecha indicada (AAAA-MM-DD).
// Nada de lo que venga en el archivo se da por bueno: tipos, tamaños y enlaces se revisan.
const lista = x => (Array.isArray(x) ? x.filter(e => e !== null && e !== undefined) : []);
const texto = (x, max = 80) => (typeof x === 'string' ? x.slice(0, max) : typeof x === 'number' ? String(x) : '');
const fecha = x => (/^\d{4}-\d{2}-\d{2}$/.test(x) ? x : ''); // una fecha mal escrita no oculta el cierre
const enlace = x => { try { const u = new URL(x); return u.protocol === 'https:' && !u.username ? u.href : ''; } catch { return ''; } };
const linea = x => (/^(1[0-2]?|[2-9]|A|B)$/.test(texto(x)) ? texto(x) : '');

export function vigentes(crudo, hoy) {
  const d = crudo && typeof crudo === 'object' && !Array.isArray(crudo) ? crudo : {};
  const activo = x => { const de = fecha(x.desde), a = fecha(x.hasta); return (!de || de <= hoy) && (!a || hoy <= a); };
  return {
    actualizado: fecha(d.actualizado),
    estaciones: lista(d.estaciones).slice(0, 300).map(e => (typeof e === 'object' ? e : { nombre: e })).filter(activo)
      .map(e => ({ nombre: texto(e.nombre) })).filter(e => e.nombre),
    tramos: lista(d.tramos).slice(0, 300).filter(t => typeof t === 'object').filter(activo)
      .map(t => ({ linea: texto(t.linea, 4), de: texto(t.de), a: texto(t.a) })),
    avisos: lista(d.avisos).slice(0, 50).filter(a => typeof a.titulo === 'string' && a.titulo).filter(activo)
      .map(a => ({ titulo: texto(a.titulo, 120), texto: texto(a.texto, 600), linea: linea(a.linea), fuente: texto(a.fuente, 120), url: enlace(a.url) })),
  };
}
export const diasDesde = (fecha, hoy) => Math.round((Date.parse(hoy) - Date.parse(fecha)) / 864e5);

const larga = iso => { const d = new Date(`${iso}T12:00:00Z`); return Number.isNaN(+d) ? iso : d.toLocaleDateString('es-MX', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }); };
// Qué tan reciente es la lista. Después de una semana ya no se presenta como confiable.
export function vigencia(actualizado, hoy) {
  if (!actualizado) return { vieja: true, fecha: '', texto: 'Los cierres no tienen fecha de revisión.' };
  const dias = Math.max(0, diasDesde(actualizado, hoy)), vieja = dias > 7, fecha = larga(actualizado);
  return { vieja, fecha, dias, texto: vieja ? `Los cierres se revisaron hace ${dias} días, el ${fecha}: pueden haber cambiado.` : `Cierres revisados el ${fecha}.` };
}
