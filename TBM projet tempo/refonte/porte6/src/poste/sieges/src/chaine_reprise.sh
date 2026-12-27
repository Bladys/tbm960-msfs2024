#!/bin/bash
# Reprise apres la pause du 24/12 a 23 h 40. A lancer depuis src/ par le tour de role : DUREE=2700 bash outils/tour.sh bash chaine_reprise.sh
# Deja faits et gardes dans travail/ : rangement (4,04 px/mm, 0 ilot superpose), peinture (peint_*.npy), ombres des groupes 1 a 8. Reste : ombres 9 a 14, reunion, cartes 4K, puis assemblage Blender (controles, sortie/sieges_bas.blend, deux vues).
S="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges"; PY="/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"; cd "$S/src" || exit 1; J="$S/travail/chaine.log"; export PRE="${PRE:-v4}" ECH="${ECH:-48}" PX="${PX:-1200}"
echo "== reprise $(date +%H:%M:%S)" >> "$J"
"$PY" -X utf8 occlusion.py 9 10 11 12 13 14 >> "$J" 2>&1 || exit 4
"$PY" -X utf8 occlusion.py reunit >> "$J" 2>&1 || exit 4
"$PY" -X utf8 compose.py >> "$J" 2>&1 || exit 5
echo "cartes faites $(date +%H:%M:%S)" >> "$J"
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src/monte.py" -- controle sortie final ${VUES:-avant oeil} < /dev/null > "$S/travail/$PRE.log" 2>&1
echo "fin $? $(date +%H:%M:%S)" >> "$S/travail/$PRE.log"
