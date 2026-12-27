#!/bin/bash
# etape.sh <nom> <script .py, chemin complet H:/...> <arguments...> : un calcul Blender par la file commune (bl), arrete si le simulateur s'ouvre. Journal : repare/<nom>.txt
cd "/h/TBM 980/TBM 960/TBM projet tempo" || exit 1; . refonte/env.sh
n="$1"; s="$2"; shift 2; j="refonte/retours_copie6/console/repare/$n.txt"; rm -f "$j.fin"
tasklist | grep -qi flightsim && { echo "simulateur ouvert : aucune cuisson"; exit 9; }
echo "debut $(date +%H:%M:%S)" > "$j"; bash refonte/retours_copie6/console/repare/garde.sh "$(basename "$(dirname "$(dirname "$s")")")*$(basename "$s")" "$j" & 
LIMITE=${LIMITE:-5400} bl "$s" "$@" >> "$j" 2>&1; echo "fin $(date +%H:%M:%S)" >> "$j"; touch "$j.fin"; tail -4 "$j"
