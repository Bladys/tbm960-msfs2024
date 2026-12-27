. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile; cd "$TR/jambe"
bl "$CO/construire.py" "$TR/jambe" brut modules=jambe nom=jambe.blend > construit.log 2>&1; grep -i "module\|erreur\|error\|trace\|enregistre\|  File\|fonte\|relief" construit.log | cut -c1-200
bl exporte.py "$TR/jambe/jambe.blend" "$TR/jambe/jambe.npz" 2>&1 | tail -2 | cut -c1-160
bl "$CO/controle.py" "$TR/jambe/jambe.blend" jambe 2>&1 | grep -v "^$" | tail -4 | cut -c1-300
"$PY" cale.py avex zoom=1.5 2>&1 | tail -1; "$PY" cale.py b boite=790,60,1060,330 zoom=3.6 mode=deux nom=_haut 2>&1 | tail -1; "$PY" cale.py b boite=795,185,835,300 zoom=9 mode=cote nom=_g1 2>&1 | tail -1; date +%H:%M
