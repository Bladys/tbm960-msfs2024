#!/bin/bash
# [PROFIL=n] essais.sh [page] : (un profil par essai simultane) lance une page d'essai dans Edge sans fenetre et affiche son texte (<pre id="r">)
B="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/essai"
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --disable-gpu --no-first-run --no-default-browser-check --disable-extensions --user-data-dir="$(cygpath -w "$B/profil_edge${PROFIL:-}")" --virtual-time-budget=${T:-20000} --dump-dom "http://127.0.0.1:8970/essai/${1:-essais.html}" 2>/dev/null \
 | "/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe" -X utf8 -c "import sys,re,html; s=sys.stdin.buffer.read().decode('utf8','replace'); m=re.search(r'<pre id=\"r\">(.*?)</pre>',s,re.S); print(html.unescape(m.group(1)) if m else s[:800])"
