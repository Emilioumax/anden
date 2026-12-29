import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { enCDMX, esDeNoche, esFestivo, estadoHorario } from '../src/horario.js';
import { diasDesde, vigencia, vigentes } from '../src/routing/cierres.js';

const leer = n => JSON.parse(readFileSync(new URL(`../src/data/${n}.json`, import.meta.url)));

test('horario: entre semana 5:00, sábado 6:00, domingo y festivo 7:00', () => {
  const abre = t => estadoHorario(new Date(t)).abre;
  assert.equal(abre('2026-12-28T18:00:00Z'), 5); // lunes
  assert.equal(abre('2026-12-26T18:00:00Z'), 6); // sábado
  assert.equal(abre('2026-12-27T18:00:00Z'), 7); // domingo
  assert.equal(abre('2026-12-25T18:00:00Z'), 7); // Navidad en viernes
});
test('horario: usa la hora de la Ciudad de México y no la del celular', () => {
  assert.equal(enCDMX(new Date('2026-12-26T05:59:00Z')).iso, '2026-12-25');
  assert.equal(estadoHorario(new Date('2026-12-28T10:59:00Z')).abierto, false); // 4:59
  assert.equal(estadoHorario(new Date('2026-12-28T11:00:00Z')).abierto, true); // 5:00
  assert.equal(estadoHorario(new Date('2026-12-29T05:30:00Z')).restan, 30); // 23:30
});
test('de noche: sigue el amanecer y el anochecer de la Ciudad de México todo el año', () => {
  const noche = t => esDeNoche(new Date(`${t}:00-06:00`));
  // Horas conocidas de salida y puesta del sol, con diez minutos de margen
  for (const [dia, sale, pone] of [['2026-12-28', '07:08', '18:06'], ['2026-06-21', '05:59', '19:18'], ['2026-03-20', '06:42', '18:46'], ['2026-09-22', '06:25', '18:32']]) {
    const mas = (h, m) => new Date(Date.UTC(2000, 0, 1, +h.slice(0, 2), +h.slice(3) + m)).toISOString().slice(11, 16);
    assert.deepEqual([mas(sale, -10), mas(sale, 10), '12:00', mas(pone, -10), mas(pone, 10), '23:59', '00:01'].map(h => noche(`${dia}T${h}`)), [true, false, false, false, true, true, true], dia);
  }
});
test('24 y 31 de diciembre: cierra a las 23:00 y anuncia la apertura del día siguiente', () => {
  const h = t => estadoHorario(new Date(`${t}:00-06:00`));
  for (const d of ['2026-12-24', '2026-12-31']) {
    assert.deepEqual([h(`${d}T22:45`).abierto, h(`${d}T22:45`).restan, h(`${d}T22:45`).cierra], [true, 15, 23]);
    assert.deepEqual([h(`${d}T23:00`).abierto, h(`${d}T23:30`).abierto, h(`${d}T23:30`).abre], [false, false, 7]);
  }
  assert.deepEqual([h('2026-12-30T23:30').abierto, h('2026-12-30T23:30').restan], [true, 30]);
  assert.deepEqual([h('2027-01-01T06:59').abierto, h('2027-01-01T07:00').abierto], [false, true]);
});
test('cierres: después de una semana la lista se presenta como vieja', () => {
  assert.equal(vigencia('2026-12-26', '2027-01-02').vieja, false);
  assert.match(vigencia('2026-12-26', '2027-01-03').texto, /hace 8 días, el 26 de diciembre de 2026: pueden haber cambiado/);
  assert.equal(vigencia('', '2027-01-03').vieja, true);
  assert.equal(vigencia('2026-12-26', '2026-12-01').dias, 0); // celular con la fecha atrasada
});
test('avisos publicados: con fecha de fin, fuente y enlace seguro', () => {
  const c = JSON.parse(readFileSync(new URL('../public/cierres.json', import.meta.url))), ids = new Set(leer('estaciones').map(e => e.nombre));
  assert.match(c.actualizado, /^\d{4}-\d{2}-\d{2}$/);
  for (const a of c.avisos) assert.ok(a.hasta && a.fuente && a.url.startsWith('https://') && a.texto.length <= 600, a.titulo);
  for (const e of c.estaciones) assert.ok(ids.has(e.nombre ?? e), `no existe: ${e.nombre ?? e}`);
  assert.equal(vigentes(c, c.actualizado).avisos.length, c.avisos.length);
});
test('festivos que se recorren al lunes', () => {
  for (const [mes, dia] of [[2, 1], [3, 15], [11, 15]]) assert.ok(esFestivo({ anio: 2027, mes, dia }), `${mes}-${dia}`);
  assert.ok(!esFestivo({ anio: 2027, mes: 2, dia: 5 }));
});
test('cierres: respeta fechas de inicio y fin', () => {
  const lista = { estaciones: ['Sevilla', { nombre: 'Merced', desde: '2027-01-01', hasta: '2027-01-31' }] };
  const nombres = hoy => vigentes(lista, hoy).estaciones.map(e => e.nombre);
  assert.deepEqual(nombres('2026-12-31'), ['Sevilla']);
  assert.deepEqual(nombres('2027-01-31'), ['Sevilla', 'Merced']);
  assert.deepEqual(nombres('2027-02-01'), ['Sevilla']);
  assert.equal(diasDesde('2026-12-25', '2027-01-04'), 10);
});
test('cierres: una lista dañada no rompe nada', () => {
  for (const x of [null, [], 'x', 5, { estaciones: 'x', tramos: {}, avisos: [null, 3, {}] }])
    assert.deepEqual(vigentes(x, '2026-12-25'), { actualizado: '', estaciones: [], tramos: [], avisos: [] });
});
test('mapa: cada tramo dibujado une a las dos estaciones que dice', () => {
  const mapa = leer('mapa'), lineas = leer('lineas');
  assert.equal(Object.keys(mapa.estaciones).length, 163);
  for (const l of lineas) {
    assert.equal(mapa.tramos[l.id].length, l.estaciones.length - 1);
    mapa.tramos[l.id].forEach((t, i) => {
      const p = t.split(' ').map(x => x.split(',').map(Number));
      for (const [q, id] of [[p[0], l.estaciones[i]], [p.at(-1), l.estaciones[i + 1]]]) {
        const e = mapa.estaciones[id];
        assert.ok(Math.hypot(e.x - q[0], e.y - q[1]) < 1, `${l.id} ${id}`);
      }
    });
  }
});
test('cierres: rechaza tipos, enlaces y tamaños peligrosos', () => {
  const r = vigentes({
    actualizado: { a: 1 }, estaciones: [{ nombre: { x: 1 } }, 'Merced', { nombre: 'Sevilla', hasta: '2026-1-5' }], tramos: [{ linea: {}, de: [], a: 5 }],
    avisos: [
      { titulo: 'a', texto: { x: 1 }, url: 'javascript:alert(1)', linea: '"><b>' }, { titulo: 'b', url: 'https://u:p@malo.test/' },
      { titulo: 'c', url: 'https://www.metro.cdmx.gob.mx/x', linea: 3 }, ...Array.from({ length: 200 }, () => ({ titulo: 'x'.repeat(9999) })),
    ],
  }, '2026-12-25');
  assert.equal(r.actualizado, '');
  assert.deepEqual(r.estaciones.map(e => e.nombre), ['Merced', 'Sevilla']); // una fecha mal escrita no oculta el cierre
  assert.deepEqual(r.tramos, [{ linea: '', de: '', a: '5' }]);
  assert.deepEqual(r.avisos.slice(0, 3).map(a => [a.texto, a.url, a.linea]), [['', '', ''], ['', '', ''], ['', 'https://www.metro.cdmx.gob.mx/x', '3']]);
  assert.equal(r.avisos.length, 50);
  assert.equal(r.avisos.at(-1).titulo.length, 120);
});
