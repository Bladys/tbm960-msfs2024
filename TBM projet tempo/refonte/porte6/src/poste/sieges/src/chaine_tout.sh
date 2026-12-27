#!/bin/bash
# A lancer par le tour de role : DUREE=2700 bash outils/tour.sh bash chaine_tout.sh [depuis] [prefixe des images]
# Cartes 4K (chaine.sh) puis, dans la meme place, assemblage final sous Blender : controles, sortie/sieges_bas.blend et vues.
S="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges"; cd "$S/src" || exit 1; d="${1:-range}"; export PRE="${2:-v4}" ECH="${ECH:-48}" PX="${PX:-1200}"
bash chaine.sh "$d" || { echo "chaine arretee" >> "$S/travail/chaine.log"; exit 1; }
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src/monte.py" -- controle sortie final ${VUES:-avant oeil} < /dev/null > "$S/travail/$PRE.log" 2>&1
echo "fin $? $(date +%H:%M:%S)" >> "$S/travail/$PRE.log"
