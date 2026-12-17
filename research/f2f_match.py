import json, re, openpyxl, subprocess, sys
from pathlib import Path
R = Path(__file__).parent
of = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', 'import {centrelink} from "./src/data/datos.js"; console.log(JSON.stringify(centrelink.map(c=>({slug:c.slug,name:c.name,suburb:c.suburb,state:c.state}))))'], cwd=R.parent))
wb = openpyxl.load_workbook(R / 'raw/sd-q1-2627.xlsx', read_only=True, data_only=True)
rows = [r for r in wb['F2F Contacts'].iter_rows(values_only=True)][2:]
names = [r[0] for r in rows if r and r[0]]
norm = lambda s: re.sub(r'[^a-z]', '', s.lower().replace('mount', 'mt').replace('service centre', ''))
by = {}
for n in names: by.setdefault(norm(re.sub(r'\(.*?\)', '', n)), []).append(n)
falt = []
for c in of:
    k = norm(c['suburb'])
    if k not in by: falt.append(c['slug'] + ' (' + c['name'] + ')')
    elif len(by[k]) > 1: print('ambiguo', c['slug'], by[k])
print('sin match', len(falt), falt)
usados = {norm(c['suburb']) for c in of}
print('F2F sin oficina', [n for n in names if norm(re.sub(r'\(.*?\)', '', n)) not in usados])
