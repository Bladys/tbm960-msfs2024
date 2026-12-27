#!/bin/bash
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null; W="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; J="$W/assemblage/journaux"
"$PY" -X utf8 -B "$W/avion/src/paquet.py" "$W/avion/projet" > "$J/livree_paquet.txt" 2>&1; echo "paquet code $? $(date +%H:%M:%S)"; grep -E "ECHEC|RESULTAT" "$J/livree_paquet.txt"
export RS_SORTIE="$W/assemblage/livree/Raystudio_N530VX" TBM_PROJET="$W/avion/projet" RS_TRAVAIL="$W/assemblage/livree/travail"; rm -f "$W/assemblage/journaux/livree_suite.txt"
( cd refonte/livree/outils; "$PY" -X utf8 -B livree.py > "$J/livree_suite.txt" 2>&1; echo "livree code $? $(date +%H:%M:%S)" )
grep -E "ALERTE|alerte|LIVREE FINIE|reprise" "$J/livree_suite.txt" | cut -c1-220
bash "$W/assemblage/suite_c5.sh"
