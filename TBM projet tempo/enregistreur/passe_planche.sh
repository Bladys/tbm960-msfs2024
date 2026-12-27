#!/bin/bash
# passe_planche.sh <vues.txt> <dossier de sortie> [de] [a] : chaque vue de la planche, camera sans la souris, une photo par vue
cd "$(dirname "$0")"; P=../refonte/essais/planche_jeu/outil; V="$P/$1"; O="$2"; mkdir -p "$O"; S="$P/suivi_planche.txt"; i=0
[ -f "$S" ] || echo "" > "$S"
while IFS= read -r l; do case "$l" in pose*) i=$((i+1));; *) continue;; esac
 [ $i -lt "${3:-1}" ] && continue; [ $i -gt "${4:-999}" ] && break
 n=$(echo "${l##*#}" | tr -d ' \r'); echo "${l%%#*}" > "$S"; sleep "${PAUSE:-4}"; bash photo.sh "$O/$n.png" ${LARG:-1920} > /dev/null; echo "$n $(date +%M:%S) $(stat -c %s "$O/$n.png")"
done < "$V"
