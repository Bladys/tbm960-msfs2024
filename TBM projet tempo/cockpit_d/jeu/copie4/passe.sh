#!/bin/bash
# passe.sh <liste.txt> <dossier> [de] [a] : chaque ligne « commande # nom » (pose... ou vue...), une photo par vue ; Camera.exe suit camera.txt tourne pendant la passe
cd "/h/TBM 980/TBM 960/TBM projet tempo/enregistreur" || exit 1
L="../cockpit_d/jeu/copie4/$1"; O="../cockpit_d/jeu/copie4/$2"; mkdir -p "$O"; i=0
taskkill //IM Camera.exe //F > /dev/null 2>&1; echo "" > camera.txt
(timeout ${DUREE:-110} ./Camera.exe suit camera.txt > "$O/camera_journal.txt" 2>&1 &) ; sleep 1
while IFS= read -r l; do [ -z "${l%%#*}" ] && continue; i=$((i+1)); [ $i -lt "${3:-1}" ] && continue; [ $i -gt "${4:-999}" ] && break
 n=$(echo "${l##*#}" | tr -d ' \r'); echo "${l%%#*}" > camera.txt; sleep "${PAUSE:-4}"; bash photo.sh "$O/$n.png" ${LARG:-1920} > /dev/null; echo "$n $(date +%M:%S) $(stat -c %s "$O/$n.png" 2>/dev/null)"
done < "$L"
