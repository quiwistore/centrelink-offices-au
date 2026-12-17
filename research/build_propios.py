"""Datos propios por ficha y para las guias, a partir de fuentes oficiales descargables (research/raw/).
Fuentes:
  - DSS Benefit and Payment Recipient Demographics, September 2026 (data.gov.au, CC BY 3.0 AU)
  - Services Australia Service Delivery quarterly operational data, Q1 2025-26 .. Q1 2026-27 (data.gov.au)
  - ABS ASGS 2024 LGA y ASGS 2021 SA2 (geo.abs.gov.au)
Salida: src/data/propios.json, src/data/telefonia.json, src/data/nacional.json
Uso: python3 research/build_propios.py
"""
import json, math, re, subprocess
from pathlib import Path
import openpyxl

R = Path(__file__).parent
RAW = R / 'raw'
OUT = R.parent / 'src/data'
of = json.loads(subprocess.check_output(['node', '--input-type=module', '-e',
    'import {centrelink} from "./src/data/datos.js"; console.log(JSON.stringify(centrelink.map(c=>({slug:c.slug,name:c.name,suburb:c.suburb,state:c.state,lat:c.latitude,lng:c.longitude,postcode:c.postcode}))))'], cwd=R.parent))
absof = json.loads((RAW / 'abs-oficinas.json').read_text())
sa2geo = json.loads((RAW / 'sa2-centroides.json').read_text())

PAY = {  # clave corta -> columna DSS
    'age': 'Age Pension', 'jobseeker': 'JobSeeker Payment', 'dsp': 'Disability Support Pension',
    'pps': 'Parenting Payment Single', 'ftba': 'Family Tax Benefit A', 'ya': 'Youth Allowance (other)',
    'yas': 'Youth Allowance (student and apprentice)', 'carer': 'Carer Payment', 'cra': 'Commonwealth Rent Assistance',
}
num = lambda v: v if isinstance(v, (int, float)) else (int(str(v).replace(',', '')) if re.fullmatch(r'[\d,]+', str(v or '').strip()) else None)

def tabla(wb, hoja, nclave):
    rows = list(wb[hoja].iter_rows(values_only=True))
    hi = next(i for i, r in enumerate(rows) if r and r[0] in ('LGA', 'SA2', 'Postcode', 'State'))
    head = rows[hi]
    out = {}
    for r in rows[hi + 1:]:
        if not r or r[0] in (None, 'Unknown', 'Total'): continue
        d = {k: num(r[head.index(c)]) for k, c in PAY.items()}
        out[str(r[0])] = {'name': r[1] if nclave == 2 else None, **d}
    tot = next(r for r in rows if r and (r[0] == 'Total' or (len(r) > 1 and r[1] == 'Total')))
    return out, {k: num(tot[head.index(c)]) for k, c in PAY.items()}

dss = openpyxl.load_workbook(RAW / 'dss-sep-2026.xlsx', read_only=True, data_only=True)
LGA, NAT = tabla(dss, 'LGA', 2)
SA2, _ = tabla(dss, 'SA2', 2)
PC, _ = tabla(dss, 'Postcode', 1)
EST, _ = tabla(dss, 'State', 1)

# --- Service Delivery (F2F por oficina, telefonía por línea, reclamos por LGA)
Q = [('sd-q1-2526.xlsx', 'Jul–Sep 2025'), ('sd-q2-2526.xlsx', 'Oct–Dec 2025'), ('sd-q3-2526.xlsx', 'Jan–Mar 2026'),
     ('sd-q4-2526.xlsx', 'Apr–Jun 2026'), ('sd-q1-2627.xlsx', 'Jul–Sep 2026')]
norm = lambda s: re.sub(r'[^a-z]', '', re.sub(r'\b(service centre|mcky|wcrs)\b', '', s.lower()).replace('mount', 'mt'))
ALIAS = {'warwickwa': 'warwickgrove', 'cairns': 'cairnscity', 'willows': 'townsvillewillows', 'paramatta': 'parramatta', 'westerncape': 'westerncapeweipa',
         'maryboroughvic': 'maryboroughvic', 'maryboroughqld': 'maryboroughqld', 'aitkenvale': 'townsvillerossriverroad'}
def clave_oficina(c):
    n = norm(c['name'])
    if n in ('maryborough', 'warwick', 'armadale'):
        n = n + c['state'].lower() if n != 'warwick' or c['state'] == 'WA' else n
    return ALIAS.get(n, n)
def clave_f2f(s):
    s = s.replace('(WA)', 'WA').replace('(NSW)', '').replace('(VIC)', 'VIC').replace('(QLD)', 'QLD')
    return norm(s)
F2F, TEL = [], []
for fn, lab in Q:
    wb = openpyxl.load_workbook(RAW / fn, read_only=True, data_only=True)
    rows = list(wb['F2F Contacts'].iter_rows(values_only=True))
    hi = next(i for i, r in enumerate(rows) if r and r[0] == 'Service Centre')
    d = {}
    for r in rows[hi + 1:]:
        if not r or not r[0]: continue
        d[clave_f2f(str(r[0]))] = {'raw': r[0], 'avg': num(r[1]), 'tot': num(r[2]), 'ss': num(r[3]), 'h': num(r[4]), 'ab': num(r[5]) if num(r[5]) is not None else r[5]}
    F2F.append(d)
    t = {}
    for r in wb['Telephony'].iter_rows(values_only=True):
        v = [x for x in r if x is not None]
        if len(v) < 6 or not isinstance(v[0], str): continue
        n = v[0].lower()
        k = ('employment' if 'employment' in n else 'families' if 'famil' in n else 'older' if 'older' in n else
             'disability' if 'disab' in n else 'youth' if 'youth' in n else 'medicare' if n.startswith('medicare customer') else
             'agency' if n == 'agency' else 'centrelink' if n in ('ssw', 'centrelink (social security)') else None)
        if k and k not in t:
            asa = str(v[5]); hh, mm, ss = (asa.split(':') + ['0', '0'])[:3] if asa.count(':') == 2 else ('0',) + tuple(asa.split(':'))
            t[k] = {'asa_min': round(int(hh) * 60 + int(mm) + int(ss) / 60, 1), 'handled': num(v[1]), 'answered': num(v[3]), 'abandoned': num(v[4]), 'congested': num(v[6]) if len(v) > 6 else None}
    TEL.append({'q': lab, **t})
    if fn == 'sd-q1-2627.xlsx':
        rows = list(wb['Social Security Claims'].iter_rows(values_only=True))
        h = list(rows[1]); col = lambda r, n: r[h.index(n)] if n in h else None
        PROG = {}
        for r in rows[2:]:
            if not r or not r[0]: continue
            PROG[str(r[0]).strip()] = {'received': num(col(r, ' Received')), 'completed': num(col(r, 'Completed')),
                'pct_within': col(r, '% Completed Within Standard') if isinstance(col(r, '% Completed Within Standard'), (int, float)) else None,
                'granted': num(col(r, 'Claims Granted')), 'rejected': num(col(r, 'Claims Rejected')), 'days': num(col(r, 'Average Days to Process'))}
        rows = list(wb['Social Security Claims by LGA'].iter_rows(values_only=True))
        hi = next(i for i, r in enumerate(rows) if r and r[0] == 'State')
        CLA = {}
        for r in rows[hi + 1:]:
            if not r or not r[1]: continue
            CLA[(r[0], norm(re.sub(r'\(.*?\)', '', str(r[1]))))] = {'received': num(r[2]), 'pct_late': r[8] if isinstance(r[8], (int, float)) else None, 'days': num(r[9])}

def dist(a, b, c, d):
    p = math.pi / 180
    h = math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))

# SA2 -> oficina más cercana (línea recta, entre todas las oficinas del dataset)
area = {}
for code, g in sa2geo.items():
    if code not in SA2 or g.get('lat') is None or g.get('lng') is None: continue
    best = min(of, key=lambda c: dist(g['lat'], g['lng'], c['lat'], c['lng']))
    area.setdefault(best['slug'], []).append((code, round(dist(g['lat'], g['lng'], best['lat'], best['lng']), 1)))

out, sin_f2f, sin_lga = {}, [], []
f2f_actual = F2F[-1]
for c in of:
    k = clave_oficina(c)
    a = absof.get(c['slug']) or {}
    lga = a.get('lga') or {}
    lcode = lga.get('lga_code_2024')
    reg = {'lga': None, 'area': None, 'f2f': None, 'pc': None}
    if lcode and lcode in LGA:
        L = LGA[lcode]
        cl = CLA.get((c['state'], norm(re.sub(r'\(.*?\)', '', L['name'] or ''))))
        reg['lga'] = {'code': lcode, 'name': L['name'], **{p: L[p] for p in PAY}, 'claims': cl}
    else: sin_lga.append(c['slug'])
    pc = c['postcode'].lstrip('0')
    if pc in PC: reg['pc'] = {'postcode': c['postcode'], **{p: PC[pc][p] for p in PAY}}
    sa = sorted(area.get(c['slug'], []), key=lambda x: -((SA2[x[0]]['age'] or 0) + (SA2[x[0]]['jobseeker'] or 0)))
    if sa:
        reg['area'] = {'n': len(sa), 'names': [SA2[x[0]]['name'] for x in sa], 'max_km': max(x[1] for x in sa),
                       **{p: sum(SA2[x[0]][p] or 0 for x in sa) for p in PAY}}
    if k not in f2f_actual and norm(c['suburb']) in f2f_actual: k = norm(c['suburb'])  # p. ej. "Northern Beaches" -> Brookvale
    serie = [F2F[i].get(k) for i in range(len(Q))]
    if serie[-1]:
        reg['f2f'] = {'serie': [{'q': Q[i][1], 'avg': s['avg'], 'tot': s['tot']} if s else None for i, s in enumerate(serie)], **serie[-1], 'f2f_name': serie[-1]['raw']}
        reg['f2f'].pop('raw', None)
    else: sin_f2f.append(c['slug'])
    out[c['slug']] = reg

# ranking por estado según visitas diarias promedio (Jul–Sep 2026)
for st in {c['state'] for c in of}:
    xs = sorted([c['slug'] for c in of if c['state'] == st and out[c['slug']]['f2f']], key=lambda s: -out[s]['f2f']['avg'])
    for i, s in enumerate(xs): out[s]['f2f']['rank'] = i + 1; out[s]['f2f']['rank_n'] = len(xs)
nat_avg = [v['avg'] for v in f2f_actual.values() if v['avg']]
meta = {'f2f_mediana': sorted(nat_avg)[len(nat_avg) // 2], 'f2f_n': len(nat_avg), 'quarter': 'July–September 2026',
        'dss_quarter': 'September 2026', 'estado': {k: {p: v[p] for p in PAY} for k, v in EST.items()}, 'nacional': NAT}
(OUT / 'propios.json').write_text(json.dumps({'meta': meta, 'oficinas': out}, ensure_ascii=False, separators=(',', ':')))
(OUT / 'telefonia.json').write_text(json.dumps(TEL, ensure_ascii=False, indent=1))
(OUT / 'nacional.json').write_text(json.dumps({'quarter': 'July–September 2026', 'dss_quarter': 'September 2026', 'programas': PROG,
    'estado': meta['estado'], 'nacional': NAT}, ensure_ascii=False, indent=1))
print('programas', {k: PROG[k] for k in ('JobSeeker Payment', 'Age Pension', 'Disability Support Pension') if k in PROG})
print('sin F2F', len(sin_f2f), sin_f2f)
print('sin LGA', sin_lga)
print('con claims', sum(1 for v in out.values() if v['lga'] and v['lga']['claims']), 'con area', sum(1 for v in out.values() if v['area']))
print('telefonia', json.dumps(TEL[-1]))
print('mediana f2f', meta['f2f_mediana'], meta['f2f_n'])
