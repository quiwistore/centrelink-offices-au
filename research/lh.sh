#!/bin/bash
# Lighthouse 12.6.1 (mobile) sobre dist servido en 127.0.0.1:48911. Uso: bash research/lh.sh
export PATH="$HOME/.nvm/versions/node/v24.14.1/bin:$PATH"
cd "$(dirname "$0")/../dist"
python3 -m http.server 48911 --bind 127.0.0.1 > /dev/null 2>&1 &
SRV=$!
sleep 1
for u in / /centrelink/shepparton-vic/ /state/victoria/ /guides/centrelink-call-wait-times/; do
  npx -y lighthouse@12.6.1 "http://127.0.0.1:48911$u" --quiet --chrome-flags="--headless=new" --output=json --output-path=/tmp/cl-lh.json > /dev/null 2>&1
  node -e "const r=require('/tmp/cl-lh.json');const c=r.categories;console.log('$u',Object.values(c).map(x=>x.id+':'+Math.round(x.score*100)).join(' '),'CLS:'+r.audits['cumulative-layout-shift'].numericValue.toFixed(3))"
done
kill $SRV
rm -f /tmp/cl-lh.json
