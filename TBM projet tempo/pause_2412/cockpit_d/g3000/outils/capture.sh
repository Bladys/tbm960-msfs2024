#!/bin/bash
# capture.sh page.html?arguments image.png largeur hauteur facteur : photo d'une page d'essai par Edge sans fenetre (profil a nous)
B="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/essai"
W=${3:-1280}; H=${4:-800}; F=${5:-1.5}
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --disable-gpu --no-first-run --no-default-browser-check --disable-extensions --hide-scrollbars \
 --user-data-dir="$(cygpath -w "$B/profil_edge")" --force-device-scale-factor=$F --window-size=$W,$H --virtual-time-budget=${T:-4000} \
 --screenshot="$(cygpath -w "$B/$2")" "http://127.0.0.1:8970/essai/$1" 2>&1 | grep -v -i -E "ERROR:|WARNING:|DevTools" | head -5
ls -la "$B/$2"
