#!/bin/bash
# poli.sh HHMM "args construit" "args cuit" : attend que volants, coque et plafond aient leurs trois cartes (ils n'ont encore rien livre), ou l'heure HHMM au plus tard, puis entre dans le tour de role
D="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d"; J="$(date +%Y%m%d)"
while :; do
  n=0; for z in volants coque plafond; do k=$(ls "$D/zones/$z/sortie/texture"/*.png 2>/dev/null | wc -l); [ "$k" -ge 3 ] && n=$((n+1)); done
  h=$(date +%H%M); [ "$(date +%Y%m%d)" != "$J" ] && h=$((10#$h+2400)); [ $n = 3 ] && { echo "les trois zones ont leurs cartes, $(date +%T)"; break; }; [ $((10#$h)) -ge $1 ] && { echo "heure limite, $(date +%T), $n zones sur 3"; break; }; [ -e "$D/zones/planche_cotes/travail/VAS_Y" ] && { rm -f "$D/zones/planche_cotes/travail/VAS_Y"; echo "signal, $(date +%T)"; break; }
  sleep 10
done
bash "$D/zones/planche_cotes/travail/enchaine.sh" "$2" "$3"
