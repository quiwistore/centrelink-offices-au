// node research/senal.mjs -> clasifica URLs del sitemap actual con señal GSC (120d): >=3 clics, o pos<15 con >=100 impresiones
import fs from 'fs';
const g = JSON.parse(fs.readFileSync('research/gsc-120d.json', 'utf8'));
const sm = fs.readFileSync('dist/sitemap-0.xml', 'utf8').match(/<loc>[^<]+<\/loc>/g).map((x) => x.slice(5, -6).replace(/^https?:\/\/[^/]+/, ''));
const senal = (v) => v && (v.c >= 3 || (v.pos < 15 && v.i >= 100));
const tipos = {};
const sin = [];
for (const u of sm) {
  const t = u.split('/')[1] || 'home';
  tipos[t] = tipos[t] || { n: 0, con: 0, c: 0 };
  tipos[t].n++; const v = g[u]; if (v) tipos[t].c += v.c;
  if (senal(v)) tipos[t].con++; else sin.push(u);
}
console.log('sitemap', sm.length, JSON.stringify(tipos));
console.log('sin señal', sin.length, sin.filter((u) => !u.startsWith('/centrelink/')).join(' '));
const fuera = Object.keys(g).filter((u) => !sm.includes(u));
console.log('en GSC fuera del sitemap', fuera.map((u) => u + ' ' + g[u].c + 'c').join(' | '));
fs.writeFileSync('research/sin-senal.txt', sin.join('\n') + '\n');
const top = Object.entries(g).sort((a, b) => b[1].c - a[1].c).slice(0, 25).map(([u, v]) => `${u} ${v.c}c ${v.i}i p${v.pos}`);
console.log(top.join('\n'));
