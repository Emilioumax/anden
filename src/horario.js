// Horario general del Metro, según mexicocity.cdmx.gob.mx (consultado el 25 de diciembre de 2026):
// lunes a viernes 5:00 a 24:00, sábados 6:00 a 24:00, domingos y festivos 7:00 a 24:00.
// El 24 y el 31 de diciembre cierra a las 23:00: así fue en 2025 y el 24 de diciembre de 2026.
const formato = new Intl.DateTimeFormat('en-US', {
  timeZone: 'America/Mexico_City', hourCycle: 'h23',
  year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric',
});

export function enCDMX(fecha = new Date()) {
  const p = Object.fromEntries(formato.formatToParts(fecha).map(x => [x.type, Number(x.value)]));
  const dos = n => String(n).padStart(2, '0');
  return { anio: p.year, mes: p.month, dia: p.day, minuto: p.hour * 60 + p.minute, iso: `${p.year}-${dos(p.month)}-${dos(p.day)}` };
}

const semana = (a, m, d) => new Date(Date.UTC(a, m - 1, d)).getUTCDay(); // 0 = domingo
const enesimoLunes = (a, m, n) => 1 + ((8 - semana(a, m, 1)) % 7) + (n - 1) * 7;

export function esFestivo({ anio, mes, dia }) {
  return ['1-1', '5-1', '9-16', '12-25'].includes(`${mes}-${dia}`)
    || (mes === 2 && dia === enesimoLunes(anio, 2, 1))
    || (mes === 3 && dia === enesimoLunes(anio, 3, 3))
    || (mes === 11 && dia === enesimoLunes(anio, 11, 3));
}
const apertura = f => { const s = semana(f.anio, f.mes, f.dia); return s === 0 || esFestivo(f) ? 7 : s === 6 ? 6 : 5; };

export function estadoHorario(fecha = new Date()) {
  const f = enCDMX(fecha), hoyAbre = apertura(f);
  const cierraAntes = f.mes === 12 && (f.dia === 24 || f.dia === 31), cierra = cierraAntes ? 23 : 24;
  const abierto = f.minuto >= hoyAbre * 60 && f.minuto < cierra * 60;
  // Si ya cerró hoy, la próxima apertura es la de mañana
  const abre = f.minuto >= cierra * 60 ? apertura(enCDMX(new Date(fecha.getTime() + 864e5))) : hoyAbre;
  return { abierto, abre, cierra, cierraAntes, festivo: esFestivo(f), restan: abierto ? cierra * 60 - f.minuto : 0 };
}

// Después del anochecer y antes del amanecer en la Ciudad de México. Fórmula solar aproximada: se equivoca por un par de minutos.
export function esDeNoche(fecha = new Date()) {
  const { anio, mes, dia, minuto } = enCDMX(fecha), r = Math.PI / 180, lat = 19.43 * r;
  const n = (Date.UTC(anio, mes - 1, dia) - Date.UTC(anio, 0, 0)) / 864e5, b = 2 * Math.PI * (n - 81) / 364;
  const inclinacion = -23.44 * r * Math.cos(2 * Math.PI * (n + 10) / 365);
  const mediodia = 756.5 - 9.87 * Math.sin(2 * b) + 7.53 * Math.cos(b) + 1.5 * Math.sin(b); // minutos desde las 0:00
  const medioDia = 4 / r * Math.acos((Math.cos(90.83 * r) - Math.sin(lat) * Math.sin(inclinacion)) / (Math.cos(lat) * Math.cos(inclinacion)));
  return minuto < mediodia - medioDia || minuto >= mediodia + medioDia;
}
