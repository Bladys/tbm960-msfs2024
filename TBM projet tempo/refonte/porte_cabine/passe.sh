# controle des passages de la porte avec tous les modules voisins, sur l'essai rapide
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
E=$R/essais/porte_cabine_brut; LIMITE=560 bl "$R/porte_cabine/avec.py" $E/fus1.blend $TF/modules $E/avec.blend ote=${1:-porte_cabine} 2>&1 | grep -E "Error|pieces" | cut -c1-1500; LIMITE=590 bl $SF/collisions_fus.py $E/avec.blend module=${2:-porte_cabine} min=${3:-.04} etats=cabine 2>&1 | grep -E "CONTACT|RESULTAT|Error" | cut -c1-230
