// ABS ASGS (geo.abs.gov.au): LGA 2024 y SA2 2021 de cada oficina + centroides de SA2. Salida en research/raw/.
// Uso: node research/abs.mjs   (crawl lento: 1 request cada ~400 ms)
import fs from 'fs';
import { centrelink } from '../src/data/datos.js';
const R = new URL('./raw/', import.meta.url).pathname; fs.mkdirSync(R, { recursive: true });
const ABS = 'https://geo.abs.gov.au/arcgis/rest/services';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function q(layer, params) {
  const u = `${ABS}/${layer}/MapServer/0/query?` + new URLSearchParams({ f: 'json', ...params });
  for (let i = 0; i < 4; i++) {
    try { const r = await fetch(u); if (r.ok) return await r.json(); } catch (e) {}
    await sleep(2000 * (i + 1));
  }
  throw new Error('fallo ' + u);
}
// 1) oficina -> LGA y SA2
const fo = R + 'abs-oficinas.json';
const of = fs.existsSync(fo) ? JSON.parse(fs.readFileSync(fo, 'utf8')) : {};
for (const c of centrelink) {
  if (of[c.slug]) continue;
  const pt = { geometry: `${c.longitude},${c.latitude}`, geometryType: 'esriGeometryPoint', inSR: '4326', spatialRel: 'esriSpatialRelIntersects', returnGeometry: 'false' };
  const l = await q('ASGS2024/LGA', { ...pt, outFields: 'lga_code_2024,lga_name_2024' }); await sleep(400);
  const s = await q('ASGS2021/SA2', { ...pt, outFields: 'sa2_code_2021,sa2_name_2021' }); await sleep(400);
  of[c.slug] = { lga: l.features?.[0]?.attributes || null, sa2: s.features?.[0]?.attributes || null };
  fs.writeFileSync(fo, JSON.stringify(of));
}
console.log('oficinas', Object.keys(of).length, 'sin LGA', Object.entries(of).filter(([, v]) => !v.lga).map(([k]) => k).join(' '));
// 2) centroides de SA2 (geometría generalizada, centroide de área del anillo exterior mayor)
const ring = (rg) => { let a = 0, x = 0, y = 0; for (let i = 0, j = rg.length - 1; i < rg.length; j = i++) { const f = rg[j][0] * rg[i][1] - rg[i][0] * rg[j][1]; a += f; x += (rg[j][0] + rg[i][0]) * f; y += (rg[j][1] + rg[i][1]) * f; } return { a: a / 2, x: x / (3 * a), y: y / (3 * a) }; };
const sa2 = {};
for (let off = 0; ; off += 1000) {
  const d = await q('ASGS2021/SA2', { where: '1=1', outFields: 'sa2_code_2021,sa2_name_2021,state_code_2021', returnGeometry: 'true', outSR: '4326', maxAllowableOffset: '0.005', geometryPrecision: '4', resultOffset: String(off), resultRecordCount: '1000', orderByFields: 'sa2_code_2021' });
  for (const f of d.features || []) {
    if (!f.geometry?.rings?.length) continue;
    let A = 0, X = 0, Y = 0;
    for (const rg of f.geometry.rings) { const r = ring(rg); A += r.a; X += r.x * r.a; Y += r.y * r.a; }
    if (!A) continue;
    sa2[f.attributes.sa2_code_2021] = { n: f.attributes.sa2_name_2021, s: f.attributes.state_code_2021, lat: +(Y / A).toFixed(4), lng: +(X / A).toFixed(4) };
  }
  console.log('sa2 offset', off, (d.features || []).length);
  if (!d.exceededTransferLimit && (d.features || []).length < 1000) break;
  await sleep(1000);
}
fs.writeFileSync(R + 'sa2-centroides.json', JSON.stringify(sa2));
console.log('sa2', Object.keys(sa2).length);
