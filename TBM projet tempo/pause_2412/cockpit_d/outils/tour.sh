#!/bin/bash
# tour.sh commande... : attend une place (3 a la fois, 4 si la memoire est large, 2 si le simulateur tourne), attend aussi tant que le fichier outils/PAUSE existe, puis lance la commande en priorite basse. DUREE=900 (secondes au plus)
# Carte graphique : cachee aux calculs (le pilote a deja bloque le PC le 24/12 a 17 h 57). GPU=1 la demande : accordee a un seul calcul a la fois, et seulement si le simulateur est ferme ; sinon le calcul se fait sur le processeur.
B="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/places"; P="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/PAUSE"; D=""; G=""
libere() { for d in "$D" "$G"; do [ -n "$d" ] && { rm -f "$d/pid"; rmdir "$d" 2>/dev/null; }; done; }
trap libere EXIT; trap 'exit 130' INT TERM
prend() { if mkdir "$B/$1" 2>/dev/null; then echo $$ > "$B/$1/pid"; return 0; fi; q=$(cat "$B/$1/pid" 2>/dev/null); if [ -n "$q" ] && ! kill -0 "$q" 2>/dev/null; then rm -f "$B/$1/pid"; rmdir "$B/$1" 2>/dev/null; fi; return 1; }
jeu=0
while [ -z "$D" ]; do
  if [ ! -e "$P" ]; then
    n=3; jeu=0; tasklist 2>/dev/null | grep -qi "^FlightSimulator2024" && { n=2; jeu=1; }
    m=$(awk '/MemFree/ {print int($2/1024)}' /proc/meminfo); [ "${m:-9999}" -lt 4500 ] && n=1; [ "${m:-9999}" -lt 1500 ] && n=0      # memoire libre en Mo : un seul calcul quand elle est basse
    [ $jeu = 0 ] && [ "${m:-0}" -ge 10000 ] && n=4      # simulateur ferme et beaucoup de memoire : quatre calculs
    for i in $(seq 1 $n); do prend "p$i" && { D="$B/p$i"; break; }; done
  fi
  [ -z "$D" ] && sleep $((3 + RANDOM % 4))
done
if [ "$GPU" = 1 ] && [ $jeu = 0 ] && prend gpu; then G="$B/gpu"; else export CUDA_VISIBLE_DEVICES=-1 HIP_VISIBLE_DEVICES=-1 CYCLES_OPTIX_TEST=0; fi
timeout "${DUREE:-900}" nice -n 15 "$@"
