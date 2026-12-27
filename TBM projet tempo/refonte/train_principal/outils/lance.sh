# bash lance.sh <ATLAS> <suite> [<suite> ...] : enchaine les suites de travail/<suite>/etapes.json, un Blender a la fois ; s'arrete a la premiere qui rate
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/train_principal/outils/env_tp.sh"; export PY LIMITE=${LIMITE:-2400} ATLAS=$1; shift
for s in "$@"; do bl "$Z/outils/suite.py" "$Z/travail/$s/etapes.json" > "$ZP/travail/$s/tout.log" 2>&1; grep -a "^###\|SUITE\|Error\|EXCEPTION" "$ZP/travail/$s/tout.log" | tail -12 | cut -c1-200; grep -q "SUITE finie" "$ZP/travail/$s/tout.log" || { echo "ARRET a $s"; exit 1; }; done
