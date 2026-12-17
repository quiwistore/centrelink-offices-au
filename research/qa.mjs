// QA: links internos sin 404, notas internas, desbordes a 390/1440 y capturas. Uso: node research/qa.mjs <carpeta-capturas>
// Servidor local en el puerto 48910 (rango asignado 48910-48919); se cierra al final.
import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';
import { spawn } from 'child_process';
const require = createRequire(process.env.HOME + '/Documents/Proyectos/herramientas-investigacion/');
const puppeteer = require('puppeteer-core');
const DIST = new URL('../dist/', import.meta.url).pathname;
const OUT = process.argv[2] || '/tmp/cl-qa';
fs.mkdirSync(OUT, { recursive: true });
// 1) links internos
const files = fs.readdirSync(DIST, { recursive: true }).filter((f) => f.endsWith('.html'));
const red = fs.readFileSync(DIST + '_redirects', 'utf8');
let rotos = new Map(), notas = [];
for (const f of files) {
  const h = fs.readFileSync(DIST + f, 'utf8');
  for (const m of h.matchAll(/href="(\/[^"#?]*)/g)) {
    const u = m[1];
    if (/\.(svg|css|js|png|ico|txt|xml)$/.test(u)) { if (!fs.existsSync(DIST + u)) rotos.set(u, f); continue; }
    const p = path.join(DIST, u, u.endsWith('/') ? 'index.html' : '');
    if (!fs.existsSync(p) && !fs.existsSync(p + '/index.html')) rotos.set(u, f + (red.includes(u + ' ') ? ' (redirect)' : ''));
  }
  const txt = h.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ');
  for (const k of ['TODO', 'FIXME', 'trámite', 'Recuperación', 'podad', 'lorem', '13 24 68', 'undefined', 'NaN']) if (txt.includes(k)) notas.push(`${f}: ${k}`);
}
console.log('links rotos', rotos.size, [...rotos].slice(0, 15));
console.log('notas/basura', notas.length, notas.slice(0, 15));
// 2) desbordes y capturas
const srv = spawn('python3', ['-m', 'http.server', '48910', '--bind', '127.0.0.1'], { cwd: DIST, stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 900));
const br = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new' });
const pags = { home: '/', ficha: '/centrelink/shepparton-vic/', ficha2: '/centrelink/parramatta-nsw/', estado: '/state/victoria/', guia: '/guides/centrelink-call-wait-times/', servicio: '/services/jobseeker-payment/' };
try {
  for (const [n, u] of Object.entries(pags)) for (const w of [390, 1440]) {
    const pg = await br.newPage(); await pg.setViewport({ width: w, height: w < 500 ? 844 : 900 });
    await pg.setRequestInterception(true);
    pg.on('request', (r) => (/googlesyndication|maps\.google|google\.com\/maps/.test(r.url()) ? r.abort() : r.continue()));
    await pg.goto('http://127.0.0.1:48910' + u, { waitUntil: 'networkidle2', timeout: 30000 });
    const over = await pg.evaluate(() => { const W = document.documentElement.clientWidth; return [...document.querySelectorAll('body *')].filter((e) => { const r = e.getBoundingClientRect(); return r.right > W + 1 && getComputedStyle(e).position !== 'fixed' && !e.closest('.table-wrap'); }).slice(0, 5).map((e) => e.tagName + '.' + e.className); });
    const sw = await pg.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    console.log(n, w, 'scrollX', sw, over.length ? over : '');
    await pg.screenshot({ path: `${OUT}/centrelink-${n}-${w}${w === 390 ? '-full' : ''}.png`, fullPage: w === 390 });
    await pg.close();
  }
} finally { await br.close(); srv.kill(); }
