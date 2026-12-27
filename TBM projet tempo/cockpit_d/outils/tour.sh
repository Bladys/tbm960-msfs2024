#!/bin/bash
# tour.sh commande... : attend une place (3 a la fois, 4 si la memoire est large, 2 si le simulateur tourne), attend aussi tant que le fichier outils/PAUSE existe, puis lance la commande en priorite basse. DUREE=900 (secondes au plus)
# Carte graphique : cachee aux calculs (le pilote a deja bloque le PC le 24/12 a 17 h 57). GPU=1 la demande : accordee a un seul calcul a la fois, et seulement si le simulateur est ferme ; sinon le calcul se fait sur le processeur.
# Ordre d'arrivee (25/12, 9 h) : chacun pose un billet dans outils/file ; passe celui dont le billet est le plus ancien. ARRIVEE=0653 garde la place d'une demande plus ancienne, relancee.
# L'attente ne lance qu'un « sleep » par tour (25/12, 8 h 35 : les anciennes boucles prenaient la moitie du processeur). refonte/JEU est ecrit par garde_jeu.ps1 regule (1 = simulateur ouvert).
B="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/places"; P="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/PAUSE"; F="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/file"; J="/h/TBM 980/TBM 960/TBM projet tempo/refonte/JEU"; D=""; G=""
libere() { [ -n "$T" ] && rm -f "$T"; for d in "$D" "$G"; do [ -n "$d" ] && { rm -f "$d/pid"; rmdir "$d" 2>/dev/null; }; done; }
trap libere EXIT; trap 'exit 130' INT TERM
prend() { local q=; if [ -d "$B/$1" ]; then read -r q 2>/dev/null < "$B/$1/pid"; [ -n "$q" ] && ! kill -0 "$q" 2>/dev/null && { rm -f "$B/$1/pid"; rmdir "$B/$1" 2>/dev/null; }; return 1; fi; mkdir "$B/$1" 2>/dev/null || return 1; echo $$ > "$B/$1/pid"; return 0; }
premier() { local b q; for b in "$F"/*; do [ "$b" = "$T" ] && return 0; q=${b##*_}; kill -0 "$q" 2>/dev/null && return 1; [ -e "$b" ] && rm -f "$b"; done; return 0; }      # vrai si aucun billet vivant n'est plus ancien ; les billets orphelins sont retires
muet() { local w=; [ -e "$P" ] || return 1; read -r w 2>/dev/null < "$P"; [ "$w" != regulateur ]; }      # la PAUSE du regulateur ne vise que les anciennes boucles
[ -n "$ARRIVEE" ] || printf -v ARRIVEE '%(%H%M)T' -1; printf -v h '%(%S)T' -1; T="$F/${ARRIVEE}${h}_$$"; mkdir -p "$F"; echo "$*" > "$T"; jeu=0
while [ -z "$D" ]; do
  if ! muet && premier; then
    n=3; jeu=0; read -r jeu 2>/dev/null < "$J"; [ "$jeu" = 1 ] && n=2 || jeu=0
    m=9999; while read -r k v _; do [ "$k" = MemFree: ] && { m=$((v / 1024)); break; }; done < /proc/meminfo
    [ $m -lt 4500 ] && n=1; [ $m -lt 1500 ] && n=0      # memoire libre en Mo : un seul calcul quand elle est basse
    [ $jeu = 0 ] && [ $m -ge 10000 ] && n=4      # simulateur ferme et beaucoup de memoire : quatre calculs
    for ((i = 1; i <= n; i++)); do prend "p$i" && { D="$B/p$i"; break; }; done
  fi
  [ -z "$D" ] && sleep $((4 + RANDOM % 4))
done
rm -f "$T"; T=""
if [ "$GPU" = 1 ] && [ $jeu = 0 ] && prend gpu; then G="$B/gpu"; else export CUDA_VISIBLE_DEVICES=-1 HIP_VISIBLE_DEVICES=-1 CYCLES_OPTIX_TEST=0; fi
timeout "${DUREE:-900}" nice -n 8 "$@"
