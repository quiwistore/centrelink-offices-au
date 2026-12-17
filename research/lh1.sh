#!/bin/bash
# Lighthouse de una URL con detalle de auditorías que fallan. Uso: bash research/lh1.sh /ruta/
export PATH="$HOME/.nvm/versions/node/v24.14.1/bin:$PATH"
cd "$(dirname "$0")/../dist"
python3 -m http.server 48912 --bind 127.0.0.1 > /dev/null 2>&1 &
SRV=$!
sleep 1
npx -y lighthouse@12.6.1 "http://127.0.0.1:48912$1" --quiet --chrome-flags="--headless=new" $2 --output=json --output-path=/tmp/cl-lh1.json > /dev/null 2>&1
node -e "const r=require('/tmp/cl-lh1.json');for(const c of Object.values(r.categories)){console.log('##',c.id,Math.round(c.score*100));for(const a of c.auditRefs){const x=r.audits[a.id];if(a.weight>0&&x.score!==null&&x.score<0.9)console.log('  -',a.id,x.score,(x.displayValue||''),JSON.stringify((x.details&&x.details.items||[]).slice(0,3).map(i=>i.node?.snippet||i.url||i.source?.url||i.description||'')).slice(0,300))}}"
kill $SRV
rm -f /tmp/cl-lh1.json
