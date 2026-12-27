# construit seulement la forme d'un ou plusieurs modules depuis la copie de travail isolee : forme.sh <modules> <nom.blend> [brut|lignes]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
QW="$R/empennage_equipements"; EE="$R/essais/empennage_equipements"; mkdir -p "$RP/essais/empennage_equipements/journaux"
LIMITE=${LIMITE:-580} bl "$QW/src/fuselage/construire_fus.py" "$EE" modules=$1 nom=$2 ${3:-brut} > "$RP/essais/empennage_equipements/journaux/forme_$2.log" 2>&1; grep -E "Error|Traceback|assert|File|triangles|enregistre|perdu|double|line " "$RP/essais/empennage_equipements/journaux/forme_$2.log" | tail -${N:-14} | cut -c1-300
