#!/bin/bash
# Pipeline completo de la recuperacion dic 2026. Uso: bash research/reconstruir.sh
# 1) fuentes oficiales -> 2) datos propios -> 3) parche de contenido sobre el json original -> 4) build + sitemap + redirects
set -e
export PATH="$HOME/.nvm/versions/node/v24.14.1/bin:$PATH"
cd "$(dirname "$0")/.."
bash research/descargar.sh > /dev/null
[ -s research/raw/sa2-centroides.json ] || node research/abs.mjs
python3 research/build_propios.py | grep -v '^telefonia\|^programas'
[ -f research/centrelink-pre-recuperacion.json ] || git show 27b0079:data/centrelink.json > research/centrelink-pre-recuperacion.json
cp research/centrelink-pre-recuperacion.json data/centrelink.json
python3 research/parche_contenido.py
python3 scripts/build-datos-js.py > /dev/null
python3 research/redirects.py
npx astro build > research/raw/build.log 2>&1 || { tail -30 research/raw/build.log; exit 1; }
python3 scripts/build-sitemap.py > /dev/null
# URLs congeladas: el build no puede cambiar ninguna URL con señal
sed 's#<loc>https://centrelinkofficesaustralia.com##;s#</loc>##' dist/sitemap.xml | grep '^ *\/' | tr -d ' ' | sort > research/raw/urls-build.txt
diff <(sort research/urls-congeladas.txt) research/raw/urls-build.txt && echo "URLs OK ($(wc -l < research/raw/urls-build.txt))"
