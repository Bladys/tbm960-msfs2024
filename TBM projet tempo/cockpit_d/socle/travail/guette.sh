#!/bin/bash
# guette.sh [secondes] : rend la main des qu'une zone depose quelque chose, qu'on m'ecrit, ou que ma passe avance
D="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d"; m() { stat -c '%n %Y' "$D"/zones/*/sortie/*_bas.blend "$D"/zones/*/sortie/texture/*.png "$D/socle/A_LIRE.md" "$D/integration/travail/jeu/model/TBM960_COCKPIT_LOD0.gltf" "$D/REPRISE_2512.md" 2>/dev/null | sed 's#.*/cockpit_d/##'; grep -c "passe terminee\|Error\|quit" "$D/socle/travail/passe4.log"; }
a=$(m); t=$SECONDS; while [ $((SECONDS-t)) -lt "${1:-3000}" ]; do sleep 30; b=$(m); [ "$a" != "$b" ] && { sleep 45; b=$(m); date "+%H:%M"; diff <(echo "$a") <(echo "$b") | grep '^>'; exit 0; }; done; echo "rien de neuf"
