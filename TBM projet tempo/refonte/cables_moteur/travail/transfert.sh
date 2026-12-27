# bash transfert.sh [vrai]   pose mes fonctions dans avion/src : la table d'abord, puis les deux fichiers de pieces ; chaque fichier est ecrit a cote, compile, construit sans Blender (atelier), puis remplace d'un coup
cd "/h/TBM 980/TBM 960/TBM projet tempo/refonte/cables_moteur/travail"; . ../../env.sh; set -e
rm -rf ../../essais/cables_moteur/transfert; mkdir -p ../../essais/cables_moteur/transfert; X="$R/essais/cables_moteur/transfert"; XP="$RP/essais/cables_moteur/transfert"
for f in construire_moteur pieces_moteur pieces_alentour; do cp "$AP/src/$f.py" "$XP/$f.base"; done
cat neuf_moteur*.py > "$XP/nm.txt"; cat neuf_alentour_*.py > "$XP/na.txt"
cp "$XP/construire_moteur.base" "$XP/construire_moteur.py"; grep -q '"NEZ_REDUCTEUR"' "$XP/construire_moteur.base" && "$PY" -X utf8 -B lignes_construire.py "$X/construire_moteur.base" "$X/construire_moteur.py" || echo "table deja faite"
"$PY" -X utf8 -B pose.py "$X/pieces_moteur.base" "$X/nm.txt" "$X/pieces_moteur.py" reference="$R/cables_moteur/avant/pieces_moteur.py" deja="$R/essais/cables_moteur/pose_moteur.py" | cut -c1-80
"$PY" -X utf8 -B pose.py "$X/pieces_alentour.base" "$X/na.txt" "$X/pieces_alentour.py" reference="$R/cables_moteur/avant/pieces_alentour.py" deja="$R/essais/cables_moteur/pose_alentour.py" | cut -c1-80
for f in construire_moteur pieces_moteur pieces_alentour; do "$PY" -c "import py_compile,sys; py_compile.compile(sys.argv[1],cfile=sys.argv[1]+'c',doraise=True)" "$X/$f.py"; done
if [ "$1" = vrai ]; then for f in construire_moteur pieces_moteur pieces_alentour; do cmp -s "$AP/src/$f.py" "$XP/$f.base" || { echo "$f a change pendant ce temps : recommencer"; exit 3; }; cp "$XP/$f.py" "$AP/src/$f.py.neuf_cm"; "$PY" -c "import os,sys; os.replace(sys.argv[1], sys.argv[2])" "$S/$f.py.neuf_cm" "$S/$f.py"; echo "pose $f"; done; cp "$XP/pieces_moteur.py" "$RP/essais/cables_moteur/pose_moteur.py"; cp "$XP/pieces_alentour.py" "$RP/essais/cables_moteur/pose_alentour.py"; fi
