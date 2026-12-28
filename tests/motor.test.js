import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { crearMotor } from '../src/routing/motor.js';

const leer = n => JSON.parse(readFileSync(new URL(`../src/data/${n}.json`, import.meta.url)));
const datos = Object.fromEntries(['lineas', 'estaciones', 'andenes', 'conexiones'].map(n => [n, leer(n)]));
const motor = crearMotor(datos);
const viaje = (a, b) => motor.rutas(motor.buscar(a).id, motor.buscar(b).id);

test('Observatorio a Pantitlán: la directa es la de menos transbordos', () => {
  const lista = viaje('Observatorio', 'Pantitlán');
  const directa = lista.find(r => r.etiquetas.includes('Menos transbordos'));
  assert.equal(directa.transbordos, 0);
  assert.equal(directa.pasos[0].linea, '1');
  assert.equal(directa.pasos[0].direccion, 'Pantitlán');
  assert.ok(lista[0].minutos < directa.minutos); // conviene cambiar a la Línea 9
});
test('El Rosario a Barranca del Muerto va por la Línea 7', () => {
  const [r] = viaje('El Rosario', 'Barranca del Muerto');
  assert.deepEqual(r.pasos.map(p => p.linea), ['7']);
});
test('Pantitlán a Universidad tiene transbordo', () => {
  assert.ok(viaje('Pantitlán', 'Universidad')[0].transbordos >= 1);
});
test('Tacubaya a Pantitlán compara las líneas 1 y 9', () => {
  const primeras = viaje('Tacubaya', 'Pantitlán').map(r => r.pasos[0].linea);
  assert.ok(primeras.includes('1') && primeras.includes('9'), primeras.join());
});
test('misma estación: sin ruta', () => assert.deepEqual(viaje('Hidalgo', 'Hidalgo'), []));
test('búsqueda sin acentos o incompleta', () => {
  assert.equal(motor.buscar('panti').nombre, 'Pantitlán');
  assert.equal(motor.buscar('zocalo').nombre, 'Zócalo/Tenochtitlan');
  assert.equal(motor.buscar(''), undefined);
});
test('las 26,406 combinaciones dan rutas continuas, sin repetir estaciones y bien ordenadas', () => {
  let total = 0;
  for (const a of datos.estaciones) for (const b of datos.estaciones) {
    if (a === b) continue;
    const lista = motor.rutas(a.id, b.id), pocas = lista.find(r => r.etiquetas.includes('Menos transbordos'));
    total++;
    assert.ok(lista.length && pocas, `${a.nombre} a ${b.nombre}`);
    for (const r of lista) {
      const todas = r.pasos.flatMap((p, k) => (k ? p.ids.slice(1) : p.ids));
      assert.equal(todas[0], a.id);
      assert.equal(todas.at(-1), b.id);
      assert.equal(new Set(todas).size, todas.length, `${a.nombre} a ${b.nombre}`);
      assert.equal(r.tramos.length, r.recorridas);
      assert.ok(!r.etiquetas.includes('Alternativa') || r.etiquetas.length === 1, 'una alternativa no puede ser también la más rápida');
      assert.equal(r.pasos.length, r.transbordos + 1);
      assert.ok(r.minutos >= lista[0].minutos && r.transbordos >= pocas.transbordos);
      r.pasos.slice(1).forEach((p, k) => assert.equal(p.ids[0], r.pasos[k].ids.at(-1)));
    }
  }
  assert.equal(total, 163 * 162);
});

const con = c => { const m = crearMotor(datos, c); return (a, b) => m.rutas(m.buscar(a).id, m.buscar(b).id); };
test('estación cerrada: no es origen ni destino, pero el tren pasa', () => {
  const v = con({ estaciones: ['Sevilla'] });
  assert.deepEqual(v('Sevilla', 'Balderas'), []);
  assert.ok(v('Chapultepec', 'Insurgentes')[0].pasos[0].estaciones.includes('Sevilla'));
});
test('no se transborda en una estación cerrada', () => {
  for (const r of con({ estaciones: ['Pantitlán'] })('Zaragoza', 'Puebla'))
    assert.ok(r.pasos.slice(1).every(p => p.estaciones[0] !== 'Pantitlán'));
});
test('tramo sin servicio: se rodea o no hay ruta', () => {
  const v = con({ tramos: [{ linea: '1', de: 'Observatorio', a: 'Tacubaya' }] });
  assert.deepEqual(v('Observatorio', 'Pantitlán'), []);
  const r = con({ tramos: [{ linea: '1', de: 'Balderas', a: 'Sevilla' }] })('Chapultepec', 'Balderas');
  assert.ok(r.length && r.every(x => x.transbordos > 0));
});
test('cierres mal escritos se reportan y el archivo publicado es válido', () => {
  assert.equal(crearMotor(datos, { estaciones: ['Pantitlan X'], tramos: [{ linea: '99', de: 'a', a: 'b' }] }).problemas.length, 2);
  const real = JSON.parse(readFileSync(new URL('../public/cierres.json', import.meta.url)));
  assert.deepEqual(crearMotor(datos, real).problemas, []);
});
