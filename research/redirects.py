"""Genera public/_redirects (Cloudflare Pages) y public/.htaccess (LiteSpeed/RunCloud) con 301 de las fichas podadas a su estado.
Uso: python3 research/redirects.py"""
import json, subprocess
from pathlib import Path
R = Path(__file__).parent.parent
pod = json.loads((R / 'src/data/podadas.json').read_text())
of = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', 'import {centrelink} from "./src/data/datos.js"; console.log(JSON.stringify(centrelink.map(c=>[c.slug,c.state_full])))'], cwd=R))
st = {s: f.lower().replace(' ', '-') for s, f in of}
pares = [(f'/centrelink/{s}/', f'/state/{st[s]}/') for s in pod]
(R / 'public/_redirects').write_text(''.join(f'{a} {b} 301\n{a[:-1]} {b} 301\n' for a, b in pares))
ht = ['# Recuperacion dic 2026: fichas sin señal en GSC -> pagina de su estado (301)', 'RewriteEngine On']
ht += [f'RewriteRule ^centrelink/{s}/?$ /state/{st[s]}/ [R=301,L]' for s in pod]
(R / 'public/.htaccess').write_text('\n'.join(ht) + '\n')
(R / 'research/podadas-301.txt').write_text(''.join(f'{a} -> {b}\n' for a, b in pares))
print(len(pares), 'redirects')
