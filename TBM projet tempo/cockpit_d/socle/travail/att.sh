#!/bin/bash
# att.sh : attend au plus 110 s, sort si une zone a pose une forme basse ou une carte, ou si l'on m'a ecrit
S="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/travail"; e() { stat -c '%Y %n' "$S/../A_LIRE.md" "$S"/../../zones/*/sortie/*_bas.blend "$S"/../../zones/*/sortie/texture/*_NORM.png 2>/dev/null; }
[ -e "$S/att.etat2" ] || e > "$S/att.etat2"
for i in 1 2 3; do n=$(e); if [ "$n" != "$(<"$S/att.etat2")" ]; then date "+%H:%M neuf"; diff "$S/att.etat2" <(echo "$n") | grep '^>' | sed 's#.*/zones/##;s#.*travail/../##'; echo "$n" > "$S/att.etat2"; exit; fi; [ $i -lt 3 ] && sleep 50; done; date "+%H:%M rien"
