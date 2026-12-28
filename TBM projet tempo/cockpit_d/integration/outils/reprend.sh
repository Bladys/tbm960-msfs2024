#!/bin/bash
# SANS_EXPORT=1 : garde le dernier export, refait l'integration et les controles
# reprend.sh : export des zones telles qu'elles sont, puis integration, puis controles. Journal : integration/journaux/reprend.txt
W="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration"; U="/h/TBM 980/TBM 960/TBM projet tempo"; cd "$U/cockpit_d/integration" || exit 1; J=journaux/reprend.txt; PY="$U/venv/Scripts/python.exe"
echo "debut $(date +%H:%M:%S)" > $J
[ -n "$SANS_EXPORT" ] || DUREE=${DUREE:-3600} bash "$U/cockpit_d/outils/tour.sh" "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python "$W/outils/exporte.py" -- sortie=jeu_neuf < /dev/null > journaux/exporte.txt 2>&1
grep "EXPORT TERMINE\|DEFAUT\|Error\|Traceback" journaux/exporte.txt | cut -c1-300 >> $J; grep -q "EXPORT TERMINE" journaux/exporte.txt || { echo "ARRET : l'export n'a pas fini, voir journaux/exporte.txt" | tee -a $J; exit 2; }
"$PY" -X utf8 -B integre.py >> $J 2>&1 || { echo "ARRET : integre.py" | tee -a $J; exit 3; }
"$PY" -X utf8 "$U/cockpit_d/g3000/radar/pose_paquets.py" --ecrit >> $J 2>&1          # integre.py refait le dossier panel/ : y remettre le moteur du radar (28/12)
"$PY" -X utf8 -B outils/tablette.py > journaux/tablette.txt 2>&1; tail -1 journaux/tablette.txt >> $J
"$PY" -X utf8 -B outils/parite.py >> $J 2>&1; nice -n 10 "$PY" -X utf8 -B outils/restes.py > journaux/restes.txt 2>&1; tail -1 journaux/restes.txt >> $J
"$PY" -X utf8 -B controle.py > journaux/controle.txt 2>&1; c=$?; grep "ECHEC\|RESULTAT" journaux/controle.txt >> $J; echo "fin $(date +%H:%M:%S)" >> $J; cut -c1-420 $J; exit $c
